from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field


class StockProductSummary(BaseModel):
    """Minimal product details nested in stock responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    sku: str


class StockVariantSummary(BaseModel):
    """Minimal variant details nested in stock responses."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str


class StockCreateRequest(BaseModel):
    """Payload for creating a stock record."""

    product_id: UUID
    variant_id: UUID | None = None
    warehouse_id: UUID
    branch_id: UUID | None = None
    quantity_on_hand: Decimal = Field(
        default=Decimal("0.000"), ge=0, max_digits=14, decimal_places=3
    )
    quantity_reserved: Decimal = Field(
        default=Decimal("0.000"), ge=0, max_digits=14, decimal_places=3
    )
    batch_number: str | None = Field(default=None, max_length=100)
    serial_number: str | None = Field(default=None, max_length=100)
    manufacture_date: date | None = None
    expiry_date: date | None = None
    is_active: bool = True


class StockUpdateRequest(BaseModel):
    """Partial update payload for a stock record."""

    variant_id: UUID | None = None
    warehouse_id: UUID | None = None
    branch_id: UUID | None = None
    quantity_on_hand: Decimal | None = Field(
        default=None, ge=0, max_digits=14, decimal_places=3
    )
    quantity_reserved: Decimal | None = Field(
        default=None, ge=0, max_digits=14, decimal_places=3
    )
    batch_number: str | None = Field(default=None, max_length=100)
    serial_number: str | None = Field(default=None, max_length=100)
    manufacture_date: date | None = None
    expiry_date: date | None = None
    is_active: bool | None = None


class StockResponse(BaseModel):
    """Public representation of a stock record."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    product_id: UUID
    product: StockProductSummary | None = None
    variant_id: UUID | None = None
    variant: StockVariantSummary | None = None
    warehouse_id: UUID
    branch_id: UUID | None = None
    quantity_on_hand: Decimal
    quantity_reserved: Decimal
    batch_number: str | None = None
    serial_number: str | None = None
    manufacture_date: date | None = None
    expiry_date: date | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def quantity_available(self) -> Decimal:
        available = self.quantity_on_hand - self.quantity_reserved
        return available if available > Decimal("0") else Decimal("0")
