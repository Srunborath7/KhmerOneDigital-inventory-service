import uuid

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Stock(Base):
    """Warehouse stock record for a product or product variant."""

    __tablename__ = "stocks"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    product_id = Column(
        UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    variant_id = Column(
        UUID(as_uuid=True),
        ForeignKey("product_variants.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    warehouse_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    branch_id = Column(UUID(as_uuid=True), nullable=True, index=True)

    quantity_on_hand = Column(
        Numeric(14, 3),
        default=0,
        server_default=text("0"),
        nullable=False,
    )
    quantity_reserved = Column(
        Numeric(14, 3),
        default=0,
        server_default=text("0"),
        nullable=False,
    )

    batch_number = Column(String(100), nullable=True, index=True)
    serial_number = Column(String(100), nullable=True, index=True)
    manufacture_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True, index=True)

    is_active = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False,
    )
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

    product = relationship("Product", lazy="selectin")
    variant = relationship("ProductVariant", lazy="selectin")
