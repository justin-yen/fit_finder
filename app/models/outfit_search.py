import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.clothing_item import ClothingItem


class SearchStatus(str, enum.Enum):
    """Status of an outfit search."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class OutfitSearch(Base, UUIDMixin, TimestampMixin):
    """Model for outfit search records."""

    __tablename__ = "outfit_searches"

    original_image_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    status: Mapped[SearchStatus] = mapped_column(
        Enum(SearchStatus, name="search_status", values_callable=lambda x: [e.value for e in x]),
        default=SearchStatus.PENDING,
        nullable=False,
    )
    gemini_analysis: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    total_items_found: Mapped[int] = mapped_column(Integer, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    searched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    clothing_items: Mapped[list["ClothingItem"]] = relationship(
        "ClothingItem",
        back_populates="search",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
