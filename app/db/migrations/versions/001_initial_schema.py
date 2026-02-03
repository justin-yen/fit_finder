"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum types
    search_status_enum = postgresql.ENUM(
        "pending", "processing", "completed", "failed",
        name="searchstatus",
        create_type=True,
    )
    search_status_enum.create(op.get_bind(), checkfirst=True)

    match_source_enum = postgresql.ENUM(
        "google_lens", "bing", "gemini",
        name="matchsource",
        create_type=True,
    )
    match_source_enum.create(op.get_bind(), checkfirst=True)

    # Create outfit_searches table
    op.create_table(
        "outfit_searches",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("original_image_url", sa.String(2048), nullable=False),
        sa.Column(
            "status",
            search_status_enum,
            nullable=False,
            server_default="pending",
        ),
        sa.Column("gemini_analysis", postgresql.JSONB, nullable=True),
        sa.Column("total_items_found", sa.Integer, default=0),
        sa.Column("error_message", sa.Text, nullable=True),
        sa.Column(
            "searched_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        ),
    )

    # Create clothing_items table
    op.create_table(
        "clothing_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "search_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("outfit_searches.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("color", postgresql.JSONB, nullable=True),
        sa.Column("material", sa.String(100), nullable=True),
        sa.Column("style", postgresql.JSONB, nullable=True),
        sa.Column("position", sa.Integer, default=0),
        sa.Column("cropped_image_url", sa.String(2048), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        ),
    )

    # Create index on search_id
    op.create_index(
        "ix_clothing_items_search_id",
        "clothing_items",
        ["search_id"],
    )

    # Create product_matches table
    op.create_table(
        "product_matches",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "clothing_item_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("clothing_items.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("product_name", sa.String(500), nullable=False),
        sa.Column("brand", sa.String(200), nullable=True),
        sa.Column("price", sa.String(50), nullable=True),
        sa.Column("product_url", sa.Text, nullable=False),
        sa.Column("product_image_url", sa.Text, nullable=True),
        sa.Column("retailer", sa.String(200), nullable=True),
        sa.Column("match_type", sa.String(50), nullable=True),
        sa.Column("confidence_score", sa.Float, nullable=True),
        sa.Column("source", match_source_enum, nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            onupdate=sa.func.now(),
            nullable=False,
        ),
    )

    # Create index on clothing_item_id
    op.create_index(
        "ix_product_matches_clothing_item_id",
        "product_matches",
        ["clothing_item_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_product_matches_clothing_item_id", table_name="product_matches")
    op.drop_table("product_matches")

    op.drop_index("ix_clothing_items_search_id", table_name="clothing_items")
    op.drop_table("clothing_items")

    op.drop_table("outfit_searches")

    # Drop enum types
    postgresql.ENUM(name="matchsource").drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name="searchstatus").drop(op.get_bind(), checkfirst=True)
