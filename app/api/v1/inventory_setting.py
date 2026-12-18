from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.setting.schema import (
    InventorySettingCreateRequest,
    InventorySettingResponse,
    InventorySettingUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.inventory_setting_repository import InventorySettingRepository
from app.services.inventory_setting_service import InventorySettingService

router = APIRouter(prefix="/inventory-settings", tags=["Inventory Settings"])


def get_inventory_setting_service(
    db: AsyncSession = Depends(get_db),
) -> InventorySettingService:
    return InventorySettingService(InventorySettingRepository(db))


@router.get("", response_model=ApiResponse[list[InventorySettingResponse]], dependencies=[Depends(require_permission("inventory_setting.read"))])
async def list_inventory_settings(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    branch_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: InventorySettingService = Depends(get_inventory_setting_service),
) -> ApiResponse[list[InventorySettingResponse]]:
    settings = await service.list_settings(
        skip=skip,
        limit=limit,
        branch_id=branch_id,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(data=settings, message="Inventory settings retrieved successfully.")


@router.get("/effective", response_model=ApiResponse[InventorySettingResponse], dependencies=[Depends(require_permission("inventory_setting.read"))])
async def get_effective_inventory_setting(
    branch_id: UUID | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: InventorySettingService = Depends(get_inventory_setting_service),
) -> ApiResponse[InventorySettingResponse]:
    setting = await service.get_effective_setting(
        company_code=company_code,
        branch_id=branch_id,
    )
    return success_response(data=setting, message="Effective inventory setting retrieved successfully.")


@router.get("/{setting_id}", response_model=ApiResponse[InventorySettingResponse], dependencies=[Depends(require_permission("inventory_setting.read"))])
async def get_inventory_setting(
    setting_id: UUID,
    service: InventorySettingService = Depends(get_inventory_setting_service),
) -> ApiResponse[InventorySettingResponse]:
    setting = await service.get_setting(setting_id)
    return success_response(data=setting, message="Inventory setting retrieved successfully.")


@router.post("", response_model=ApiResponse[InventorySettingResponse], status_code=status.HTTP_201_CREATED)
async def create_inventory_setting(
    payload: InventorySettingCreateRequest,
    token: TokenPayload = Depends(require_permission("inventory_setting.create")),
    company_code: str | None = Depends(get_company_code),
    service: InventorySettingService = Depends(get_inventory_setting_service),
) -> ApiResponse[InventorySettingResponse]:
    setting = await service.create_setting(
        payload,
        create_by=token.sub,
        company_code=company_code,
    )
    return success_response(data=setting, message="Inventory setting created successfully.")


@router.patch("/{setting_id}", response_model=ApiResponse[InventorySettingResponse], dependencies=[Depends(require_permission("inventory_setting.update"))])
async def update_inventory_setting(
    setting_id: UUID,
    payload: InventorySettingUpdateRequest,
    service: InventorySettingService = Depends(get_inventory_setting_service),
) -> ApiResponse[InventorySettingResponse]:
    setting = await service.update_setting(setting_id, payload)
    return success_response(data=setting, message="Inventory setting updated successfully.")


@router.delete("/{setting_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("inventory_setting.delete"))])
async def delete_inventory_setting(
    setting_id: UUID,
    service: InventorySettingService = Depends(get_inventory_setting_service),
) -> None:
    await service.delete_setting(setting_id)
