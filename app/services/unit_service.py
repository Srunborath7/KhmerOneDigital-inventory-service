from uuid import UUID

from app.core.exception import ConflictException, NotFoundException
from app.domain.unit.model import Unit
from app.domain.unit.schema import UnitCreateRequest, UnitUpdateRequest
from app.repositories.unit_repository import UnitRepository
from app.services.base.base_service import BaseService


class UnitService(BaseService[Unit, UnitRepository]):
    """Business logic for Unit of Measure management."""

    def __init__(self, repo: UnitRepository) -> None:
        super().__init__(repo, entity_name="Unit")

    async def get_unit(self, unit_id: UUID) -> Unit:
        unit = await self.repo.get_active_by_id(unit_id)
        if unit is None:
            raise NotFoundException("Unit not found.")
        return unit

    async def list_units(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Unit]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_unit(
        self,
        payload: UnitCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Unit:
        if await self.repo.get_by_name(payload.name) is not None:
            raise ConflictException("Unit name already exists.")
        if await self.repo.get_by_symbol(payload.symbol) is not None:
            raise ConflictException("Unit symbol already exists.")

        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        unit = Unit(**data)
        return await self.repo.create(unit)

    async def update_unit(
        self,
        unit_id: UUID,
        payload: UnitUpdateRequest,
    ) -> Unit:
        unit = await self.get_unit(unit_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] != unit.name:
            if await self.repo.get_by_name(data["name"]) is not None:
                raise ConflictException("Unit name already exists.")

        if "symbol" in data and data["symbol"] != unit.symbol:
            if await self.repo.get_by_symbol(data["symbol"]) is not None:
                raise ConflictException("Unit symbol already exists.")

        return await self.repo.update(unit, data)

    async def delete_unit(self, unit_id: UUID) -> None:
        unit = await self.get_unit(unit_id)
        await self.repo.soft_delete(unit)
