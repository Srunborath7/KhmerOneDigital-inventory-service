"""create product_details table

Revision ID: 0008_product_detail
Revises: 0007_stock
Create Date: 2026-12-22 08:45:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008_product_detail"
down_revision: Union[str, Sequence[str], None] = "0007_stock"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "product_details",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("brand_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("model_number", sa.String(length=100), nullable=True),
        sa.Column("manufacturer", sa.String(length=150), nullable=True),
        sa.Column("origin_country", sa.String(length=100), nullable=True),
        sa.Column("weight_kg", sa.Numeric(precision=10, scale=3), nullable=True),
        sa.Column("length_cm", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("width_cm", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("height_cm", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("warranty_months", sa.Integer(), nullable=True),
        sa.Column(
            "specifications",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.Column("notes", sa.String(length=1000), nullable=True),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column("create_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("company_code", sa.String(length=64), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["brand_id"], ["brands.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_product_details_product_id",
        "product_details",
        ["product_id"],
        unique=True,
    )
    op.create_index(
        "ix_product_details_brand_id",
        "product_details",
        ["brand_id"],
        unique=False,
    )
    op.create_index(
        "ix_product_details_create_by",
        "product_details",
        ["create_by"],
        unique=False,
    )
    op.create_index(
        "ix_product_details_company_code",
        "product_details",
        ["company_code"],
        unique=False,
    )
    op.execute(sa.text("ALTER TABLE products DROP COLUMN IF EXISTS made_in_country"))


def downgrade() -> None:
    op.drop_index("ix_product_details_company_code", table_name="product_details")
    op.drop_index("ix_product_details_create_by", table_name="product_details")
    op.drop_index("ix_product_details_brand_id", table_name="product_details")
    op.drop_index("ix_product_details_product_id", table_name="product_details")
    op.drop_table("product_details")
