import uuid

from sqlalchemy import Boolean, Column, DateTime, Integer, String, func, text
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class InventorySetting(Base):
    """Company or branch-level inventory policy settings."""

    __tablename__ = "inventory_settings"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    branch_id = Column(UUID(as_uuid=True), nullable=True, index=True)

    # Stock & valuation policies
    allow_negative_stock = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    costing_method = Column(
        String(24),
        default="fifo",
        server_default=text("'fifo'"),
        nullable=False,
    )
    default_low_stock_threshold = Column(
        Integer,
        default=10,
        server_default=text("10"),
        nullable=False,
    )
    low_stock_alert_enabled = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )

    # SKU, barcode & tracking policies
    auto_generate_sku = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )
    sku_prefix = Column(
        String(16),
        default="SKU-",
        server_default=text("'SKU-'"),
        nullable=False,
    )
    auto_generate_barcode = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    barcode_prefix = Column(
        String(16),
        default="BC-",
        server_default=text("'BC-'"),
        nullable=False,
    )
    require_batch_tracking = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    require_expiry_date = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )
    require_serial_number = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False,
    )

    # Approval & warehouse defaults
    require_adjustment_approval = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )
    require_transfer_approval = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )
    default_warehouse_id = Column(UUID(as_uuid=True), nullable=True, index=True)

    # Standard tenant & audit fields
    is_active = Column(Boolean, default=True, server_default=text("true"), nullable=False)
    create_by = Column(UUID(as_uuid=True), nullable=True, index=True)
    company_code = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    deleted_at = Column(DateTime(timezone=True), nullable=True)
