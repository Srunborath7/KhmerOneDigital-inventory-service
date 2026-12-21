"""create stocks table

Revision ID: 0007_stock
Revises: 0006_product_variant
Create Date: 2026-12-21 14:10:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0007_stock"
down_revision: Union[str, Sequence[str], None] = "0006_product_variant"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "stocks",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("variant_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "quantity_on_hand",
            sa.Numeric(precision=14, scale=3),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "quantity_reserved",
            sa.Numeric(precision=14, scale=3),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("batch_number", sa.String(length=100), nullable=True),
        sa.Column("serial_number", sa.String(length=100), nullable=True),
        sa.Column("manufacture_date", sa.Date(), nullable=True),
        sa.Column("expiry_date", sa.Date(), nullable=True),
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
        sa.ForeignKeyConstraint(
            ["variant_id"], ["product_variants.id"], ondelete="SET NULL"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_stocks_product_id", "stocks", ["product_id"], unique=False)
    op.create_index("ix_stocks_variant_id", "stocks", ["variant_id"], unique=False)
    op.create_index("ix_stocks_warehouse_id", "stocks", ["warehouse_id"], unique=False)
    op.create_index("ix_stocks_branch_id", "stocks", ["branch_id"], unique=False)
    op.create_index("ix_stocks_batch_number", "stocks", ["batch_number"], unique=False)
    op.create_index("ix_stocks_serial_number", "stocks", ["serial_number"], unique=False)
    op.create_index("ix_stocks_expiry_date", "stocks", ["expiry_date"], unique=False)
    op.create_index("ix_stocks_create_by", "stocks", ["create_by"], unique=False)
    op.create_index("ix_stocks_company_code", "stocks", ["company_code"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_stocks_company_code", table_name="stocks")
    op.drop_index("ix_stocks_create_by", table_name="stocks")
    op.drop_index("ix_stocks_expiry_date", table_name="stocks")
    op.drop_index("ix_stocks_serial_number", table_name="stocks")
    op.drop_index("ix_stocks_batch_number", table_name="stocks")
    op.drop_index("ix_stocks_branch_id", table_name="stocks")
    op.drop_index("ix_stocks_warehouse_id", table_name="stocks")
    op.drop_index("ix_stocks_variant_id", table_name="stocks")
    op.drop_index("ix_stocks_product_id", table_name="stocks")
    op.drop_table("stocks")
