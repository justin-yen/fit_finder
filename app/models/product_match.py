import enum
import uuid

from sqlalchemy import Enum, Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin
from app.models.clothing_item import ClothingItem


class MatchSource(str, enum.Enum):
    """Source of the product match."""

    GOOGLE_LENS = "google_lens"
    BING = "bing"
    GEMINI = "gemini"


class ProductMatch(Base, UUIDMixin, TimestampMixin):
    """Model for product matches found for clothing items."""

    __tablename__ = "product_matches"

    clothing_item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("clothing_items.id", ondelete="CASCADE"),
        nullable=False,
    )
    product_name: Mapped[str] = mapped_column(String(500), nullable=False)
    brand: Mapped[str | None] = mapped_column(String(200), nullable=True)
    price: Mapped[str | None] = mapped_column(String(50), nullable=True)  # Stored as string for currency flexibility
    product_url: Mapped[str] = mapped_column(Text, nullable=False)
    product_image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    retailer: Mapped[str | None] = mapped_column(String(200), nullable=True)
    match_type: Mapped[str | None] = mapped_column(String(50), nullable=True)  # "exact", "similar", etc.
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    source: Mapped[MatchSource] = mapped_column(
        Enum(MatchSource, name="match_source", values_callable=lambda x: [e.value for e in x]),
        nullable=False,
    )

    # Relationships
    clothing_item: Mapped["ClothingItem"] = relationship(
        "ClothingItem",
        back_populates="product_matches",
    )
