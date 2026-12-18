from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator

CostingMethod = Literal["fifo", "lifo", "average"]


class InventorySettingCreateRequest(BaseModel):
    """Payload for creating company or branch inventory settings."""

    branch_id: UUID | None = None
    allow_negative_stock: bool = False
    costing_method: CostingMethod = "fifo"
    default_low_stock_threshold: int = Field(default=10, ge=0, le=100000)
    low_stock_alert_enabled: bool = True
    auto_generate_sku: bool = True
    sku_prefix: str = Field(default="SKU-", min_length=1, max_length=16)
    auto_generate_barcode: bool = False
    barcode_prefix: str = Field(default="BC-", min_length=1, max_length=16)
    require_batch_tracking: bool = False
    require_expiry_date: bool = False
    require_serial_number: bool = False
    require_adjustment_approval: bool = True
    require_transfer_approval: bool = True
    default_warehouse_id: UUID | None = None
    is_active: bool = True

    @model_validator(mode="after")
    def validate_policies(self) -> "InventorySettingCreateRequest":
        if self.auto_generate_sku and not self.sku_prefix.strip():
            raise ValueError("sku_prefix is required when auto_generate_sku is True.")
        if self.auto_generate_barcode and not self.barcode_prefix.strip():
            raise ValueError(
                "barcode_prefix is required when auto_generate_barcode is True."
            )
        return self


class InventorySettingUpdateRequest(BaseModel):
    """Partial update payload for inventory settings."""

    branch_id: UUID | None = None
    allow_negative_stock: bool | None = None
    costing_method: CostingMethod | None = None
    default_low_stock_threshold: int | None = Field(default=None, ge=0, le=100000)
    low_stock_alert_enabled: bool | None = None
    auto_generate_sku: bool | None = None
    sku_prefix: str | None = Field(default=None, min_length=1, max_length=16)
    auto_generate_barcode: bool | None = None
    barcode_prefix: str | None = Field(default=None, min_length=1, max_length=16)
    require_batch_tracking: bool | None = None
    require_expiry_date: bool | None = None
    require_serial_number: bool | None = None
    require_adjustment_approval: bool | None = None
    require_transfer_approval: bool | None = None
    default_warehouse_id: UUID | None = None
    is_active: bool | None = None


class InventorySettingResponse(BaseModel):
    """Public representation of inventory settings."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    branch_id: UUID | None = None
    allow_negative_stock: bool
    costing_method: str
    default_low_stock_threshold: int
    low_stock_alert_enabled: bool
    auto_generate_sku: bool
    sku_prefix: str
    auto_generate_barcode: bool
    barcode_prefix: str
    require_batch_tracking: bool
    require_expiry_date: bool
    require_serial_number: bool
    require_adjustment_approval: bool
    require_transfer_approval: bool
    default_warehouse_id: UUID | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
