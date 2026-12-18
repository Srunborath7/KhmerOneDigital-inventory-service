from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UnitCreateRequest(BaseModel):
    """Payload for creating a unit of measure."""

    name: str = Field(min_length=1, max_length=100, examples=["Kilogram"])
    symbol: str = Field(min_length=1, max_length=24, examples=["kg"])
    description: str | None = Field(default=None, max_length=255)
    is_active: bool = True


class UnitUpdateRequest(BaseModel):
    """Partial update payload for a unit of measure."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    symbol: str | None = Field(default=None, min_length=1, max_length=24)
    description: str | None = Field(default=None, max_length=255)
    is_active: bool | None = None


class UnitResponse(BaseModel):
    """Public representation of a unit of measure."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    symbol: str
    description: str | None = None
    is_active: bool
    create_by: UUID | None = None
    company_code: str | None = None
    created_at: datetime
    updated_at: datetime
