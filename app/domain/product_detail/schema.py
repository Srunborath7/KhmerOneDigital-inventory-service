from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProductSummary(BaseModel):
    """Minimal parent product details nested in product detail responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    sku: str


class BrandSummary(BaseModel):
    """Minimal brand details nested in product detail responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class ProductDetailBase(BaseModel):
    """Shared fields for product detail schemas."""

    brand_id: UUID | None = None
    model_number: str | None = Field(default=None, max_length=100)
    manufacturer: str | None = Field(default=None, max_length=150)
    origin_country: str | None = Field(default=None, max_length=100)
    weight_kg: Decimal | None = Field(default=None, ge=0)
    length_cm: Decimal | None = Field(default=None, ge=0)
    width_cm: Decimal | None = Field(default=None, ge=0)
    height_cm: Decimal | None = Field(default=None, ge=0)
    warranty_months: int | None = Field(default=None, ge=0)
    specifications: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = Field(default=None, max_length=1000)
    is_active: bool = True


class ProductDetailCreateRequest(ProductDetailBase):
    """Payload for creating a product detail record."""

    product_id: UUID


class ProductDetailUpdateRequest(BaseModel):
    """Partial update payload for a product detail record."""

    brand_id: UUID | None = None
    model_number: str | None = Field(default=None, max_length=100)
    manufacturer: str | None = Field(default=None, max_length=150)
    origin_country: str | None = Field(default=None, max_length=100)
    weight_kg: Decimal | None = Field(default=None, ge=0)
    length_cm: Decimal | None = Field(default=None, ge=0)
    width_cm: Decimal | None = Field(default=None, ge=0)
    height_cm: Decimal | None = Field(default=None, ge=0)
    warranty_months: int | None = Field(default=None, ge=0)
    specifications: dict[str, Any] | None = None
    notes: str | None = Field(default=None, max_length=1000)
    is_active: bool | None = None


class ProductDetailResponse(BaseModel):
    """Public representation of a product detail record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    product: ProductSummary | None = None
    brand_id: UUID | None = None
    brand: BrandSummary | None = None
    model_number: str | None = None
    manufacturer: str | None = None
    origin_country: str | None = None
    weight_kg: Decimal | None = None
    length_cm: Decimal | None = None
    width_cm: Decimal | None = None
    height_cm: Decimal | None = None
    warranty_months: int | None = None
    specifications: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
