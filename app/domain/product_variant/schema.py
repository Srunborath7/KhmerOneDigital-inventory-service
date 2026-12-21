from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ProductSummary(BaseModel):
    """Minimal parent product details nested in variant responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    sku: str


class ProductVariantCreateRequest(BaseModel):
    """Payload for creating a product variant."""

    product_id: UUID
    name: str = Field(min_length=1, max_length=150)
    attributes: dict[str, str] = Field(default_factory=dict)
    is_active: bool = True


class ProductVariantUpdateRequest(BaseModel):
    """Partial update payload for a product variant."""

    name: str | None = Field(default=None, min_length=1, max_length=150)
    attributes: dict[str, str] | None = None
    is_active: bool | None = None


class ProductVariantResponse(BaseModel):
    """Public representation of a product variant."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    product: ProductSummary | None = None
    name: str
    attributes: dict[str, str] = Field(default_factory=dict)
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
