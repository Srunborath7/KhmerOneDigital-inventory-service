"""create units table

Revision ID: 0003_unit
Revises: 0002_inventory_setting
Create Date: 2026-12-18 14:35:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_unit"
down_revision: Union[str, Sequence[str], None] = "0002_inventory_setting"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "units",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("symbol", sa.String(length=24), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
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
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("symbol"),
    )
    op.create_index("ix_units_name", "units", ["name"], unique=True)
    op.create_index("ix_units_symbol", "units", ["symbol"], unique=True)
    op.create_index("ix_units_create_by", "units", ["create_by"], unique=False)
    op.create_index("ix_units_company_code", "units", ["company_code"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_units_company_code", table_name="units")
    op.drop_index("ix_units_create_by", table_name="units")
    op.drop_index("ix_units_symbol", table_name="units")
    op.drop_index("ix_units_name", table_name="units")
    op.drop_table("units")
