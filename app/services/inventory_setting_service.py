from uuid import UUID

from app.core.exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.domain.setting.model import InventorySetting
from app.domain.setting.schema import (
    InventorySettingCreateRequest,
    InventorySettingUpdateRequest,
)
from app.repositories.inventory_setting_repository import InventorySettingRepository
from app.services.base.base_service import BaseService


class InventorySettingService(
    BaseService[InventorySetting, InventorySettingRepository]
):
    """Business logic for InventorySetting management."""

    def __init__(self, repo: InventorySettingRepository) -> None:
        super().__init__(repo, entity_name="InventorySetting")

    async def get_setting(self, setting_id: UUID) -> InventorySetting:
        setting = await self.repo.get_active_by_id(setting_id)
        if setting is None:
            raise NotFoundException("Inventory setting not found.")
        return setting

    async def get_effective_setting(
        self,
        company_code: str | None = None,
        branch_id: UUID | None = None,
    ) -> InventorySetting:
        setting = await self.repo.get_effective(
            company_code=company_code,
            branch_id=branch_id,
        )
        if setting is None:
            raise NotFoundException("No active inventory setting configured.")
        return setting

    async def list_settings(
        self,
        skip: int = 0,
        limit: int = 100,
        branch_id: UUID | None = None,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[InventorySetting]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            branch_id=branch_id,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_setting(
        self,
        payload: InventorySettingCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> InventorySetting:
        existing = await self.repo.get_by_scope(
            company_code=company_code,
            branch_id=payload.branch_id,
        )
        if existing is not None:
            raise ConflictException(
                "An inventory setting already exists for this scope."
            )

        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        setting = InventorySetting(**data)
        return await self.repo.create(setting)

    async def update_setting(
        self,
        setting_id: UUID,
        payload: InventorySettingUpdateRequest,
    ) -> InventorySetting:
        setting = await self.get_setting(setting_id)
        data = payload.model_dump(exclude_unset=True)

        if "branch_id" in data and data["branch_id"] != setting.branch_id:
            existing = await self.repo.get_by_scope(
                company_code=setting.company_code,
                branch_id=data["branch_id"],
                exclude_id=setting.id,
            )
            if existing is not None:
                raise ConflictException(
                    "An inventory setting already exists for this scope."
                )

        auto_sku = data.get("auto_generate_sku", setting.auto_generate_sku)
        sku_prefix = data.get("sku_prefix", setting.sku_prefix)
        if auto_sku and not str(sku_prefix or "").strip():
            raise BadRequestException(
                "sku_prefix is required when auto_generate_sku is True."
            )

        auto_barcode = data.get("auto_generate_barcode", setting.auto_generate_barcode)
        barcode_prefix = data.get("barcode_prefix", setting.barcode_prefix)
        if auto_barcode and not str(barcode_prefix or "").strip():
            raise BadRequestException(
                "barcode_prefix is required when auto_generate_barcode is True."
            )

        return await self.repo.update(setting, data)

    async def delete_setting(self, setting_id: UUID) -> None:
        setting = await self.get_setting(setting_id)
        await self.repo.soft_delete(setting)
