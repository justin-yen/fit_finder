import logging
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.exceptions import ProductSearchError

logger = logging.getLogger(__name__)
settings = get_settings()

SERPAPI_BASE_URL = "https://serpapi.com/search"


class SerpAPIClient:
    """Client for SerpAPI Google Lens searches."""

    def __init__(self):
        self.api_key = settings.serpapi_api_key

    async def search_by_image_url(
        self,
        image_url: str,
        search_query: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Search for products using Google Lens via SerpAPI.

        Args:
            image_url: URL of the image to search
            search_query: Optional text query to refine visual search results

        Returns:
            List of product matches
        """
        try:
            params = {
                "engine": "google_lens",
                "url": image_url,
                "api_key": self.api_key,
            }

            # Add text query to refine visual search (e.g., "blue cotton shirt")
            if search_query:
                params["q"] = search_query

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(SERPAPI_BASE_URL, params=params)
                response.raise_for_status()
                data = response.json()

            # Extract visual matches (product results)
            visual_matches = data.get("visual_matches", [])
            products = []

            for match in visual_matches[:15]:  # Limit to top 15 results
                product = self._parse_visual_match(match)
                if product:
                    products.append(product)

            # Also check knowledge graph for exact product matches
            knowledge_graph = data.get("knowledge_graph", [])
            for item in knowledge_graph[:5]:
                product = self._parse_knowledge_graph_item(item)
                if product:
                    products.append(product)

            logger.info(f"SerpAPI found {len(products)} products for image")
            return products

        except httpx.HTTPError as e:
            logger.error(f"SerpAPI request failed: {e}")
            raise ProductSearchError(f"Google Lens search failed: {e}")
        except Exception as e:
            logger.error(f"SerpAPI search error: {e}")
            raise ProductSearchError(f"Product search failed: {e}")

    def _parse_visual_match(self, match: dict[str, Any]) -> dict[str, Any] | None:
        """Parse a visual match result into product format."""
        if not match.get("link"):
            return None

        # Extract price if available
        price = None
        if "price" in match:
            price_info = match["price"]
            if isinstance(price_info, dict):
                price = price_info.get("extracted_value") or price_info.get("value")
            else:
                price = str(price_info)

        return {
            "product_name": match.get("title", "Unknown Product"),
            "brand": self._extract_brand(match),
            "price": price,
            "product_url": match.get("link"),
            "product_image_url": match.get("thumbnail"),
            "retailer": match.get("source"),
            "match_type": "visual_match",
            "confidence_score": match.get("position", 1) / 20,  # Rough confidence based on position
            "source": "google_lens",
        }

    def _parse_knowledge_graph_item(self, item: dict[str, Any]) -> dict[str, Any] | None:
        """Parse a knowledge graph item into product format."""
        link = item.get("link") or item.get("source", {}).get("link")
        if not link:
            return None

        return {
            "product_name": item.get("title", "Unknown Product"),
            "brand": item.get("subtitle"),
            "price": item.get("price"),
            "product_url": link,
            "product_image_url": item.get("thumbnail"),
            "retailer": item.get("source", {}).get("name") if isinstance(item.get("source"), dict) else None,
            "match_type": "exact_match",
            "confidence_score": 0.9,  # Knowledge graph matches are typically high confidence
            "source": "google_lens",
        }

    def _extract_brand(self, match: dict[str, Any]) -> str | None:
        """Try to extract brand from match data."""
        # Check source name for known retailers (might contain brand)
        source = match.get("source", "")
        title = match.get("title", "")

        # Common brand extraction patterns
        # If title starts with a known brand pattern
        known_brands = ["Nike", "Adidas", "Zara", "H&M", "Uniqlo", "Levi's", "Gap", "Ralph Lauren"]
        for brand in known_brands:
            if title.lower().startswith(brand.lower()):
                return brand

        return None


# Singleton instance
_serpapi_client: SerpAPIClient | None = None


def get_serpapi_client() -> SerpAPIClient:
    """Get or create SerpAPI client singleton."""
    global _serpapi_client
    if _serpapi_client is None:
        _serpapi_client = SerpAPIClient()
    return _serpapi_client
