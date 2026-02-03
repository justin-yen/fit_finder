import uuid
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.exceptions import ImageAnalysisError
from app.models import MatchSource, OutfitSearch, SearchStatus
from app.services.search_orchestrator import SearchOrchestrator


@pytest.fixture
def mock_db():
    """Create a mock database session."""
    db = AsyncMock()
    db.add = MagicMock()
    db.commit = AsyncMock()
    db.flush = AsyncMock()
    db.refresh = AsyncMock()
    return db


@pytest.fixture
def mock_gemini():
    """Create a mock Gemini client."""
    return AsyncMock()


@pytest.fixture
def orchestrator(mock_db, mock_gemini):
    """Create a SearchOrchestrator with mocked dependencies."""
    with patch(
        "app.services.search_orchestrator.get_gemini_client",
        return_value=mock_gemini,
    ):
        return SearchOrchestrator(mock_db)


@pytest.fixture
def sample_search():
    """Create a sample OutfitSearch for testing."""
    search = OutfitSearch(
        id=uuid.uuid4(),
        original_image_url="https://example.com/outfit.jpg",
        status=SearchStatus.PENDING,
    )
    return search


@pytest.fixture
def gemini_response_with_products():
    """Sample Gemini response with clothing items and product matches."""
    return {
        "items": [
            {
                "category": "shirt",
                "description": "White Oxford button-down shirt",
                "color": {"primary": "white"},
                "material": "cotton",
                "style": {"fit": "regular", "occasion": "business casual"},
                "position": 1,
                "product_matches": [
                    {
                        "product_name": "Brooks Brothers Oxford Shirt",
                        "brand": "Brooks Brothers",
                        "price": "$89.50",
                        "product_url": "https://brooksbrothers.com/oxford",
                        "product_image_url": "https://brooksbrothers.com/img.jpg",
                        "retailer": "Brooks Brothers",
                        "match_type": "exact",
                        "confidence_score": 0.95,
                    },
                    {
                        "product_name": "Uniqlo Oxford Shirt",
                        "brand": "Uniqlo",
                        "price": "$29.90",
                        "product_url": "https://uniqlo.com/oxford",
                        "retailer": "Uniqlo",
                        "match_type": "similar",
                        "confidence_score": 0.85,
                    },
                ],
            },
            {
                "category": "pants",
                "description": "Navy blue chinos",
                "color": {"primary": "navy"},
                "material": "cotton",
                "style": {"fit": "slim", "occasion": "casual"},
                "position": 2,
                "product_matches": [
                    {
                        "product_name": "J.Crew Stretch Chinos",
                        "brand": "J.Crew",
                        "price": "$79.50",
                        "product_url": "https://jcrew.com/chinos",
                        "retailer": "J.Crew",
                        "match_type": "similar",
                        "confidence_score": 0.88,
                    },
                ],
            },
        ],
        "overall_style": "business casual",
        "confidence": 0.90,
    }


class TestExecuteSearch:
    """Tests for SearchOrchestrator.execute_search method."""

    @pytest.mark.asyncio
    async def test_execute_search_success(
        self, orchestrator, mock_gemini, sample_search, mock_db, gemini_response_with_products
    ):
        """Test successful search with clothing items and product matches."""
        mock_gemini.analyze_outfit.return_value = gemini_response_with_products

        result = await orchestrator.execute_search(sample_search)

        # Verify Gemini was called
        mock_gemini.analyze_outfit.assert_called_once_with("https://example.com/outfit.jpg")

        # Verify search status was updated
        assert result.status == SearchStatus.COMPLETED
        assert result.total_items_found == 2

        # Verify DB operations - should have added 2 clothing items + 3 product matches
        assert mock_db.add.call_count == 5  # 2 items + 3 products
        mock_db.commit.assert_called()

    @pytest.mark.asyncio
    async def test_execute_search_no_items_found(self, orchestrator, mock_gemini, sample_search):
        """Test search when Gemini finds no clothing items."""
        mock_gemini.analyze_outfit.return_value = {"items": []}

        result = await orchestrator.execute_search(sample_search)

        assert result.status == SearchStatus.COMPLETED
        assert result.total_items_found == 0

    @pytest.mark.asyncio
    async def test_execute_search_items_without_products(
        self, orchestrator, mock_gemini, sample_search, mock_db
    ):
        """Test search when Gemini finds items but no product matches."""
        mock_gemini.analyze_outfit.return_value = {
            "items": [
                {
                    "category": "jacket",
                    "description": "Vintage leather jacket",
                    "position": 1,
                    "product_matches": [],  # No products found
                }
            ]
        }

        result = await orchestrator.execute_search(sample_search)

        assert result.status == SearchStatus.COMPLETED
        assert result.total_items_found == 1
        # Only 1 clothing item added, no products
        assert mock_db.add.call_count == 1

    @pytest.mark.asyncio
    async def test_execute_search_gemini_failure(
        self, orchestrator, mock_gemini, sample_search, mock_db
    ):
        """Test search handles Gemini failures gracefully."""
        mock_gemini.analyze_outfit.side_effect = ImageAnalysisError("Failed to analyze image")

        with pytest.raises(ImageAnalysisError):
            await orchestrator.execute_search(sample_search)

        # Verify search status was set to failed
        assert sample_search.status == SearchStatus.FAILED
        assert "Failed to analyze image" in sample_search.error_message
        mock_db.commit.assert_called()

    @pytest.mark.asyncio
    async def test_execute_search_stores_gemini_analysis(
        self, orchestrator, mock_gemini, sample_search, gemini_response_with_products
    ):
        """Test that Gemini analysis is stored in the search record."""
        mock_gemini.analyze_outfit.return_value = gemini_response_with_products

        result = await orchestrator.execute_search(sample_search)

        assert result.gemini_analysis == gemini_response_with_products
        assert result.gemini_analysis["overall_style"] == "business casual"

    @pytest.mark.asyncio
    async def test_execute_search_limits_products_to_10(
        self, orchestrator, mock_gemini, sample_search, mock_db
    ):
        """Test that only top 10 products per item are saved."""
        # Create response with 15 product matches
        mock_gemini.analyze_outfit.return_value = {
            "items": [
                {
                    "category": "shirt",
                    "description": "Test shirt",
                    "position": 1,
                    "product_matches": [
                        {
                            "product_name": f"Product {i}",
                            "product_url": f"https://example.com/{i}",
                        }
                        for i in range(15)
                    ],
                }
            ]
        }

        await orchestrator.execute_search(sample_search)

        # Should add 1 clothing item + 10 products (limited from 15)
        from app.models import ProductMatch

        product_adds = [
            call for call in mock_db.add.call_args_list if isinstance(call[0][0], ProductMatch)
        ]
        assert len(product_adds) == 10

    @pytest.mark.asyncio
    async def test_execute_search_product_source_is_gemini(
        self, orchestrator, mock_gemini, sample_search, mock_db, gemini_response_with_products
    ):
        """Test that product matches have source set to Gemini."""
        mock_gemini.analyze_outfit.return_value = gemini_response_with_products

        await orchestrator.execute_search(sample_search)

        # Check that all ProductMatch records have source=GEMINI
        from app.models import ProductMatch

        for call in mock_db.add.call_args_list:
            obj = call[0][0]
            if isinstance(obj, ProductMatch):
                assert obj.source == MatchSource.GEMINI

    @pytest.mark.asyncio
    async def test_execute_search_handles_missing_product_fields(
        self, orchestrator, mock_gemini, sample_search, mock_db
    ):
        """Test that missing optional product fields are handled."""
        mock_gemini.analyze_outfit.return_value = {
            "items": [
                {
                    "category": "shoes",
                    "description": "White sneakers",
                    "position": 3,
                    "product_matches": [
                        {
                            "product_name": "Nike Air Force 1",
                            "product_url": "https://nike.com/af1",
                            # Missing: brand, price, retailer, etc.
                        }
                    ],
                }
            ]
        }

        # Should not raise an error
        result = await orchestrator.execute_search(sample_search)
        assert result.status == SearchStatus.COMPLETED
