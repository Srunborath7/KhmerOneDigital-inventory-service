"""create inventory_settings table

Revision ID: 0002_inventory_setting
Revises: 0001_category
Create Date: 2026-12-18 14:32:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_inventory_setting"
down_revision: Union[str, Sequence[str], None] = "0001_category"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "inventory_settings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "allow_negative_stock",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "costing_method",
            sa.String(length=24),
            server_default=sa.text("'fifo'"),
            nullable=False,
        ),
        sa.Column(
            "default_low_stock_threshold",
            sa.Integer(),
            server_default=sa.text("10"),
            nullable=False,
        ),
        sa.Column(
            "low_stock_alert_enabled",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "auto_generate_sku",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "sku_prefix",
            sa.String(length=16),
            server_default=sa.text("'SKU-'"),
            nullable=False,
        ),
        sa.Column(
            "auto_generate_barcode",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "barcode_prefix",
            sa.String(length=16),
            server_default=sa.text("'BC-'"),
            nullable=False,
        ),
        sa.Column(
            "require_batch_tracking",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "require_expiry_date",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "require_serial_number",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column(
            "require_adjustment_approval",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column(
            "require_transfer_approval",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.Column("default_warehouse_id", postgresql.UUID(as_uuid=True), nullable=True),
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
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_inventory_settings_branch_id", "inventory_settings", ["branch_id"], unique=False)
    op.create_index(
        "ix_inventory_settings_default_warehouse_id",
        "inventory_settings",
        ["default_warehouse_id"],
        unique=False,
    )
    op.create_index("ix_inventory_settings_create_by", "inventory_settings", ["create_by"], unique=False)
    op.create_index(
        "ix_inventory_settings_company_code",
        "inventory_settings",
        ["company_code"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_inventory_settings_company_code", table_name="inventory_settings")
    op.drop_index("ix_inventory_settings_create_by", table_name="inventory_settings")
    op.drop_index("ix_inventory_settings_default_warehouse_id", table_name="inventory_settings")
    op.drop_index("ix_inventory_settings_branch_id", table_name="inventory_settings")
    op.drop_table("inventory_settings")
