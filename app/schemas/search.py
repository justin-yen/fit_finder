from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ColorInfo(BaseModel):
    """Color information for a clothing item."""

    primary: str | None = None
    secondary: str | None = None
    pattern: str | None = None


class StyleInfo(BaseModel):
    """Style information for a clothing item."""

    fit: str | None = None
    pattern: str | None = None
    occasion: str | None = None


class ProductMatchResponse(BaseModel):
    """Response schema for a product match."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_name: str
    brand: str | None = None
    price: str | None = None
    product_url: str
    product_image_url: str | None = None
    retailer: str | None = None
    match_type: str | None = None
    confidence_score: float | None = None
    source: str


class ClothingItemResponse(BaseModel):
    """Response schema for a clothing item."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category: str
    description: str
    color: ColorInfo | dict | None = None
    material: str | None = None
    style: StyleInfo | dict | None = None
    position: int
    cropped_image_url: str | None = None
    product_matches: list[ProductMatchResponse] = Field(default_factory=list)


class SearchRequest(BaseModel):
    """Request schema for initiating a search."""

    image_url: HttpUrl = Field(..., description="S3 URL of the uploaded image")


class SearchResponse(BaseModel):
    """Response schema for a search result."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    original_image_url: str
    status: str
    total_items_found: int
    gemini_analysis: dict | None = None
    error_message: str | None = None
    searched_at: datetime
    created_at: datetime
    clothing_items: list[ClothingItemResponse] = Field(default_factory=list)


class SearchStatusResponse(BaseModel):
    """Response schema for search status check."""

    id: UUID
    status: str
    total_items_found: int
    error_message: str | None = None
