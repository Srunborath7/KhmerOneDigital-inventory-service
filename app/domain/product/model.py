import uuid

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, Numeric, String, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Product(Base):
    """Product record."""

    __tablename__ = "products"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    sku = Column(String(64), nullable=False, unique=True, index=True)
    barcode = Column(String(64), nullable=True, unique=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    description = Column(String(500), nullable=True)
    product_type = Column(
        String(24),
        default="storable",
        server_default=text("'storable'"),
        nullable=False,
    )
    image_url = Column(String(500), nullable=True)

    category_id = Column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    unit_id = Column(
        UUID(as_uuid=True),
        ForeignKey("units.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    cost_price = Column(
        Numeric(14, 2),
        default=0,
        server_default=text("0"),
        nullable=False,
    )
    sale_price = Column(
        Numeric(14, 2),
        default=0,
        server_default=text("0"),
        nullable=False,
    )

    low_stock_threshold = Column(Integer, nullable=True)
    track_batch = Column(Boolean, default=False, server_default=text("false"), nullable=False)
    track_expiry = Column(Boolean, default=False, server_default=text("false"), nullable=False)
    track_serial = Column(Boolean, default=False, server_default=text("false"), nullable=False)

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

    category = relationship("Category", lazy="selectin")
    unit = relationship("Unit", lazy="selectin")
    variants = relationship("ProductVariant", back_populates="product", lazy="selectin")
    detail = relationship(
        "ProductDetail",
        back_populates="product",
        uselist=False,
        lazy="selectin",
    )
