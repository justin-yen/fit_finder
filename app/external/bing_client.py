import logging
from typing import Any
from urllib.parse import quote

import httpx

from app.core.config import get_settings
from app.core.exceptions import ProductSearchError

logger = logging.getLogger(__name__)
settings = get_settings()

BING_VISUAL_SEARCH_URL = "https://api.bing.microsoft.com/v7.0/images/visualsearch"
BING_IMAGE_SEARCH_URL = "https://api.bing.microsoft.com/v7.0/images/search"


class BingClient:
    """Client for Bing Visual Search API (fallback)."""

    def __init__(self):
        self.api_key = settings.bing_api_key

    @property
    def is_available(self) -> bool:
        """Check if Bing API is configured."""
        return self.api_key is not None and len(self.api_key) > 0

    async def search_by_description(
        self,
        description: str,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Search for products using text description via Bing Image Search.

        This is a fallback when visual search doesn't yield results.

        Args:
            description: Text description of the clothing item
            category: Optional category to refine search

        Returns:
            List of product matches
        """
        if not self.is_available:
            logger.warning("Bing API key not configured, skipping fallback search")
            return []

        try:
            # Build search query
            query = description
            if category:
                query = f"{category} {query}"
            query = f"{query} buy online"

            headers = {"Ocp-Apim-Subscription-Key": self.api_key}
            params = {
                "q": query,
                "count": 10,
                "mkt": "en-US",
                "imageType": "Shopping",
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    BING_IMAGE_SEARCH_URL,
                    headers=headers,
                    params=params,
                )
                response.raise_for_status()
                data = response.json()

            # Parse results
            products = []
            for idx, item in enumerate(data.get("value", [])[:10]):
                product = self._parse_search_result(item, idx)
                if product:
                    products.append(product)

            logger.info(f"Bing found {len(products)} products for: {query[:50]}...")
            return products

        except httpx.HTTPError as e:
            logger.error(f"Bing search request failed: {e}")
            return []  # Return empty list for fallback, don't raise
        except Exception as e:
            logger.error(f"Bing search error: {e}")
            return []

    async def search_by_image_url(
        self,
        image_url: str,
    ) -> list[dict[str, Any]]:
        """
        Search for products using Bing Visual Search API.

        Args:
            image_url: URL of the image to search

        Returns:
            List of product matches
        """
        if not self.is_available:
            logger.warning("Bing API key not configured, skipping visual search")
            return []

        try:
            headers = {"Ocp-Apim-Subscription-Key": self.api_key}

            # Use the image URL in the request
            data = {
                "imageInfo": {
                    "url": image_url,
                },
            }

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    BING_VISUAL_SEARCH_URL,
                    headers=headers,
                    json=data,
                )
                response.raise_for_status()
                result = response.json()

            # Parse visual search results
            products = []
            tags = result.get("tags", [])

            for tag in tags:
                actions = tag.get("actions", [])
                for action in actions:
                    if action.get("actionType") == "ProductVisualSearch":
                        items = action.get("data", {}).get("value", [])
                        for idx, item in enumerate(items[:10]):
                            product = self._parse_visual_result(item, idx)
                            if product:
                                products.append(product)

            logger.info(f"Bing Visual Search found {len(products)} products")
            return products

        except httpx.HTTPError as e:
            logger.error(f"Bing Visual Search request failed: {e}")
            return []
        except Exception as e:
            logger.error(f"Bing Visual Search error: {e}")
            return []

    def _parse_search_result(
        self,
        item: dict[str, Any],
        position: int,
    ) -> dict[str, Any] | None:
        """Parse a Bing Image Search result into product format."""
        host_page_url = item.get("hostPageUrl")
        if not host_page_url:
            return None

        return {
            "product_name": item.get("name", "Unknown Product"),
            "brand": None,
            "price": None,
            "product_url": host_page_url,
            "product_image_url": item.get("thumbnailUrl") or item.get("contentUrl"),
            "retailer": item.get("hostPageDomainFriendlyName"),
            "match_type": "text_search",
            "confidence_score": max(0.1, 0.7 - (position * 0.05)),  # Decrease confidence with position
            "source": "bing",
        }

    def _parse_visual_result(
        self,
        item: dict[str, Any],
        position: int,
    ) -> dict[str, Any] | None:
        """Parse a Bing Visual Search result into product format."""
        web_search_url = item.get("webSearchUrl")
        host_page_url = item.get("hostPageUrl")
        url = host_page_url or web_search_url

        if not url:
            return None

        # Try to extract price
        price = None
        offers = item.get("offers", {})
        if offers and isinstance(offers, dict):
            price_value = offers.get("lowPrice") or offers.get("price")
            currency = offers.get("priceCurrency", "USD")
            if price_value:
                price = f"{currency} {price_value}"

        return {
            "product_name": item.get("name", "Unknown Product"),
            "brand": item.get("brand"),
            "price": price,
            "product_url": url,
            "product_image_url": item.get("thumbnailUrl") or item.get("contentUrl"),
            "retailer": item.get("hostPageDomainFriendlyName"),
            "match_type": "visual_match",
            "confidence_score": max(0.2, 0.8 - (position * 0.05)),
            "source": "bing",
        }


# Singleton instance
_bing_client: BingClient | None = None


def get_bing_client() -> BingClient:
    """Get or create Bing client singleton."""
    global _bing_client
    if _bing_client is None:
        _bing_client = BingClient()
    return _bing_client
