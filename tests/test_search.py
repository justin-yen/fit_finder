import uuid
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_search_validation(client: AsyncClient):
    """Test that search requires a valid image URL."""
    response = await client.post(
        "/api/v1/search",
        json={"image_url": "not-a-valid-url"},
    )
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_get_search_not_found(client: AsyncClient):
    """Test getting a non-existent search returns 404."""
    fake_id = uuid.uuid4()
    response = await client.get(f"/api/v1/search/{fake_id}")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_search_request_schema():
    """Test search request schema validation."""
    from app.schemas import SearchRequest

    # Valid URL
    request = SearchRequest(image_url="https://example.com/image.jpg")
    assert str(request.image_url) == "https://example.com/image.jpg"

    # Invalid URL raises validation error
    with pytest.raises(Exception):
        SearchRequest(image_url="not-a-url")


@pytest.mark.asyncio
async def test_search_response_schema():
    """Test search response schema."""
    from datetime import datetime
    from uuid import uuid4

    from app.schemas import SearchResponse

    response = SearchResponse(
        id=uuid4(),
        original_image_url="https://example.com/image.jpg",
        status="completed",
        total_items_found=2,
        searched_at=datetime.now(),
        created_at=datetime.now(),
        clothing_items=[],
    )
    assert response.status == "completed"
    assert response.total_items_found == 2
