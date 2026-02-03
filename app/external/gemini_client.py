import json
import logging
from typing import Any

import google.generativeai as genai
import httpx

from app.core.config import get_settings
from app.core.exceptions import ImageAnalysisError

logger = logging.getLogger(__name__)
settings = get_settings()

# Configure Gemini
genai.configure(api_key=settings.gemini_api_key)

OUTFIT_ANALYSIS_PROMPT = """Analyze this outfit image and identify each distinct clothing item or \
accessory worn by the person. For each item, provide detailed information AND search for matching \
products available for purchase online.

For each clothing item, provide:

1. **Item Details:**
   - category: The type of clothing (e.g., "shirt", "pants", "jacket", "shoes", "hat", "bag")
   - description: A detailed description suitable for product search (include brand if visible)
   - color: Primary and secondary colors, and any patterns
   - material: Best guess at the material (cotton, denim, leather, etc.)
   - style: Fit, pattern, and occasion (casual, formal, athletic, etc.)
   - position: Order from top to bottom (0 = topmost like hat, higher = lower like shoes)

2. **Product Matches** (find 3-5 similar products available for purchase):
   - Search for products that closely match this specific item
   - Include exact matches if the brand is identifiable
   - Include similar alternatives from different brands/retailers
   - For each product match, provide:
     - product_name: Full product name
     - brand: Brand name
     - price: Price with currency (e.g., "$49.99", "€39.00")
     - product_url: Direct URL to purchase the product
     - product_image_url: URL of the product image (if available)
     - retailer: Store/website name (e.g., "Amazon", "Nordstrom", "ASOS")
     - match_type: "exact" if same product, "similar" if similar style
     - confidence_score: 0.0-1.0 how confident this is a good match

Return your response as a JSON object with this structure:
{
    "items": [
        {
            "category": "shirt",
            "description": "White Oxford button-down shirt with blue pinstripes",
            "color": {
                "primary": "white",
                "secondary": "blue",
                "pattern": "pinstripe"
            },
            "material": "cotton",
            "style": {
                "fit": "regular",
                "pattern": "pinstripe",
                "occasion": "business casual"
            },
            "position": 1,
            "product_matches": [
                {
                    "product_name": "Brooks Brothers Oxford Shirt",
                    "brand": "Brooks Brothers",
                    "price": "$89.50",
                    "product_url": "https://www.brooksbrothers.com/...",
                    "product_image_url": "https://...",
                    "retailer": "Brooks Brothers",
                    "match_type": "exact",
                    "confidence_score": 0.95
                },
                {
                    "product_name": "Charles Tyrwhitt Non-Iron Oxford",
                    "brand": "Charles Tyrwhitt",
                    "price": "$69.00",
                    "product_url": "https://www.ctshirts.com/...",
                    "product_image_url": "https://...",
                    "retailer": "Charles Tyrwhitt",
                    "match_type": "similar",
                    "confidence_score": 0.85
                }
            ]
        }
    ],
    "overall_style": "business casual",
    "confidence": 0.85
}

Important:
- Only include clearly visible clothing items
- Be specific in descriptions to help with product matching
- Provide REAL product URLs from actual retailers (not placeholder URLs)
- Include a mix of price points when possible
- Prioritize well-known retailers with good availability"""


class GeminiClient:
    """Client for Google Gemini Vision API."""

    def __init__(self):
        self.model = genai.GenerativeModel("gemini-2.5-flash")

    async def analyze_outfit(self, image_url: str) -> dict[str, Any]:
        """
        Analyze an outfit image, identify clothing items, and find matching products.

        Args:
            image_url: URL of the image to analyze

        Returns:
            Dictionary containing identified clothing items with product matches
        """
        try:
            # Download image from URL
            async with httpx.AsyncClient() as client:
                response = await client.get(image_url, follow_redirects=True)
                response.raise_for_status()
                image_data = response.content
                content_type = response.headers.get("content-type", "image/jpeg")

            # Determine MIME type
            mime_type = content_type.split(";")[0].strip()
            if mime_type not in ["image/jpeg", "image/png", "image/webp", "image/gif"]:
                mime_type = "image/jpeg"

            # Create image part for Gemini
            image_part = {
                "mime_type": mime_type,
                "data": image_data,
            }

            # Generate content with Gemini using Google Search grounding
            response = self.model.generate_content(
                [OUTFIT_ANALYSIS_PROMPT, image_part],
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    top_p=0.95,
                    max_output_tokens=8192,
                ),
                # tools="google_search_retrieval",
            )

            # Parse the response
            response_text = response.text.strip()

            print("Gemini response text:", response_text)

            # Extract JSON from response (handle markdown code blocks)
            if "```json" in response_text:
                json_start = response_text.index("```json") + 7
                # json_end = len(response_text)-1
                json_end = response_text.index("``", json_start)
                response_text = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.index("```") + 3
                json_end = response_text.index("```", json_start)
                response_text = response_text[json_start:json_end].strip()

            analysis = json.loads(response_text)

            # Validate response structure
            if "items" not in analysis:
                analysis = {"items": [], "overall_style": "unknown", "confidence": 0.0}

            # Log results
            total_products = sum(
                len(item.get("product_matches", [])) for item in analysis.get("items", [])
            )
            logger.info(
                f"Gemini identified {len(analysis.get('items', []))} clothing items "
                f"with {total_products} total product matches"
            )
            return analysis

        except httpx.HTTPError as e:
            logger.error(f"Failed to download image: {e}")
            raise ImageAnalysisError(f"Failed to download image: {e}")
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response: {e}")
            raise ImageAnalysisError(f"Failed to parse Gemini response: {e}")
        except Exception as e:
            logger.error(f"Gemini analysis failed: {e}")
            raise ImageAnalysisError(f"Image analysis failed: {e}")


# Singleton instance
_gemini_client: GeminiClient | None = None


def get_gemini_client() -> GeminiClient:
    """Get or create Gemini client singleton."""
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient()
    return _gemini_client
