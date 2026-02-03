import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ImageAnalysisError
from app.external.gemini_client import get_gemini_client
from app.models import ClothingItem, MatchSource, OutfitSearch, ProductMatch, SearchStatus

logger = logging.getLogger(__name__)


class SearchOrchestrator:
    """Orchestrates the outfit search pipeline using Gemini for analysis and product matching."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.gemini = get_gemini_client()

    async def execute_search(self, search: OutfitSearch) -> OutfitSearch:
        """
        Execute the full search pipeline for an outfit.

        Gemini analyzes the image, identifies clothing items, and finds matching products
        all in a single API call using Google Search grounding.

        Args:
            search: The OutfitSearch record to process

        Returns:
            Updated OutfitSearch with results
        """
        try:
            # Update status to processing
            search.status = SearchStatus.PROCESSING
            await self.db.commit()

            # Analyze image and find products with Gemini
            logger.info(f"Analyzing image and finding products for search {search.id}")
            analysis = await self.gemini.analyze_outfit(search.original_image_url)
            search.gemini_analysis = analysis

            items = analysis.get("items", [])
            if not items:
                logger.warning(f"No clothing items detected for search {search.id}")
                search.status = SearchStatus.COMPLETED
                search.total_items_found = 0
                await self.db.commit()
                return search

            logger.info(f"Found {len(items)} clothing items with product matches")

            # Create ClothingItem and ProductMatch records
            for item_data in items:
                clothing_item = ClothingItem(
                    id=uuid.uuid4(),
                    search_id=search.id,
                    category=item_data.get("category", "unknown"),
                    description=item_data.get("description", ""),
                    color=item_data.get("color"),
                    material=item_data.get("material"),
                    style=item_data.get("style"),
                    position=item_data.get("position", 0),
                )
                self.db.add(clothing_item)
                await self.db.flush()  # Get ID assigned

                # Create ProductMatch records from Gemini's matches
                product_matches = item_data.get("product_matches", [])
                for product_data in product_matches[:10]:  # Limit to top 10
                    product_match = ProductMatch(
                        id=uuid.uuid4(),
                        clothing_item_id=clothing_item.id,
                        product_name=product_data.get("product_name", "Unknown"),
                        brand=product_data.get("brand"),
                        price=product_data.get("price"),
                        product_url=product_data.get("product_url", ""),
                        product_image_url=product_data.get("product_image_url"),
                        retailer=product_data.get("retailer"),
                        match_type=product_data.get("match_type"),
                        confidence_score=product_data.get("confidence_score"),
                        source=MatchSource.GEMINI,
                    )
                    self.db.add(product_match)

                logger.info(
                    f"Created {len(product_matches)} product matches for "
                    f"{clothing_item.category} item"
                )

            # Update search status
            search.status = SearchStatus.COMPLETED
            search.total_items_found = len(items)
            await self.db.commit()

            # Refresh to load relationships
            await self.db.refresh(search)
            return search

        except ImageAnalysisError as e:
            logger.error(f"Image analysis failed for search {search.id}: {e}")
            search.status = SearchStatus.FAILED
            search.error_message = str(e)
            await self.db.commit()
            raise

        except Exception as e:
            logger.error(f"Search pipeline failed for {search.id}: {e}")
            search.status = SearchStatus.FAILED
            search.error_message = f"Search failed: {str(e)}"
            await self.db.commit()
            raise


def get_search_orchestrator(db: AsyncSession) -> SearchOrchestrator:
    """Create a new SearchOrchestrator instance."""
    return SearchOrchestrator(db)
