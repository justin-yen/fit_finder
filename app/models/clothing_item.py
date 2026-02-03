import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.outfit_search import OutfitSearch
    from app.models.product_match import ProductMatch


class ClothingItem(Base, UUIDMixin, TimestampMixin):
    """Model for individual clothing items detected in an outfit."""

    __tablename__ = "clothing_items"

    search_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("outfit_searches.id", ondelete="CASCADE"),
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)  # e.g., "shirt", "pants"
    description: Mapped[str] = mapped_column(Text, nullable=False)
    color: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # {"primary": "blue", "secondary": "white"}
    material: Mapped[str | None] = mapped_column(String(100), nullable=True)
    style: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # {"fit": "slim", "pattern": "solid"}
    position: Mapped[int] = mapped_column(Integer, default=0)  # Order in the outfit (top to bottom)
    cropped_image_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)

    # Relationships
    search: Mapped["OutfitSearch"] = relationship(
        "OutfitSearch",
        back_populates="clothing_items",
    )
    product_matches: Mapped[list["ProductMatch"]] = relationship(
        "ProductMatch",
        back_populates="clothing_item",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
