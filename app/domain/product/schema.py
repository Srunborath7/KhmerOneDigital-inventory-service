from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ProductType = Literal["storable", "consumable", "service"]


class CategorySummary(BaseModel):
    """Minimal category details nested in product responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class UnitSummary(BaseModel):
    """Minimal unit details nested in product responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    symbol: str


class ProductCreateRequest(BaseModel):
    """Payload for creating a product (sku may be auto-generated if omitted)."""

    sku: str | None = Field(default=None, min_length=1, max_length=64)
    barcode: str | None = Field(default=None, min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    product_type: ProductType = "storable"
    image_url: str | None = Field(default=None, max_length=500)
    made_in_country: str | None = Field(default=None, max_length=100)
    category_id: UUID | None = None
    unit_id: UUID | None = None
    cost_price: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=14, decimal_places=2)
    sale_price: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=14, decimal_places=2)
    low_stock_threshold: int | None = Field(default=None, ge=0, le=100000)
    track_batch: bool = False
    track_expiry: bool = False
    track_serial: bool = False
    is_active: bool = True


class ProductUpdateRequest(BaseModel):
    """Partial update payload for a product."""

    sku: str | None = Field(default=None, min_length=1, max_length=64)
    barcode: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=500)
    product_type: ProductType | None = None
    image_url: str | None = Field(default=None, max_length=500)
    made_in_country: str | None = Field(default=None, max_length=100)
    category_id: UUID | None = None
    unit_id: UUID | None = None
    cost_price: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)
    low_stock_threshold: int | None = Field(default=None, ge=0, le=100000)
    track_batch: bool | None = None
    track_expiry: bool | None = None
    track_serial: bool | None = None
    is_active: bool | None = None


class ProductResponse(BaseModel):
    """Public representation of a product."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sku: str
    barcode: str | None = None
    name: str
    description: str | None = None
    product_type: str
    image_url: str | None = None
    made_in_country: str | None = None
    category_id: UUID | None = None
    category: CategorySummary | None = None
    unit_id: UUID | None = None
    unit: UnitSummary | None = None
    cost_price: Decimal
    sale_price: Decimal
    low_stock_threshold: int | None = None
    track_batch: bool
    track_expiry: bool
    track_serial: bool
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
