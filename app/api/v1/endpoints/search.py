import uuid
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models import OutfitSearch, SearchStatus
from app.models.clothing_item import ClothingItem
from app.schemas import SearchRequest, SearchResponse
from app.services.search_orchestrator import get_search_orchestrator

router = APIRouter()


@router.post("", response_model=SearchResponse, status_code=status.HTTP_201_CREATED)
async def create_search(
    request: SearchRequest,
    db: AsyncSession = Depends(get_db),
) -> SearchResponse:
    """
    Submit an image for outfit analysis and product search.

    This endpoint:
    1. Creates a new search record
    2. Analyzes the image with Gemini Vision
    3. Searches for matching products
    4. Returns the complete results

    Note: This is a synchronous operation that may take 10-30 seconds.
    """
    # Create search record
    search = OutfitSearch(
        id=uuid.uuid4(),
        original_image_url=str(request.image_url),
        status=SearchStatus.PENDING,
    )
    db.add(search)
    await db.commit()
    await db.refresh(search)

    # Execute search pipeline
    orchestrator = get_search_orchestrator(db)
    try:
        search = await orchestrator.execute_search(search)
    except Exception as e:
        # Search is already marked as failed in orchestrator
        await db.refresh(search)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}",
        )

    # Reload with all relationships eagerly loaded
    result = await db.execute(
        select(OutfitSearch)
        .where(OutfitSearch.id == search.id)
        .options(
            selectinload(OutfitSearch.clothing_items).selectinload(ClothingItem.product_matches)
        )
    )
    search = result.scalar_one()

    return SearchResponse.model_validate(search)


@router.get("/{search_id}", response_model=SearchResponse)
async def get_search(
    search_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> SearchResponse:
    """
    Retrieve a search by ID.

    Returns the search record with all clothing items and product matches.
    """
    result = await db.execute(
        select(OutfitSearch)
        .where(OutfitSearch.id == search_id)
        .options(
            selectinload(OutfitSearch.clothing_items).selectinload(ClothingItem.product_matches)
        )
    )
    search = result.scalar_one_or_none()

    if not search:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Search with ID {search_id} not found",
        )

    return SearchResponse.model_validate(search)
