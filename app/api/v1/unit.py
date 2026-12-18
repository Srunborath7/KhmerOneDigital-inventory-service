from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.unit.schema import (
    UnitCreateRequest,
    UnitResponse,
    UnitUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.unit_repository import UnitRepository
from app.services.unit_service import UnitService

router = APIRouter(prefix="/units", tags=["Units"])


def get_unit_service(db: AsyncSession = Depends(get_db)) -> UnitService:
    return UnitService(UnitRepository(db))


@router.get(
    "",
    response_model=ApiResponse[list[UnitResponse]],
    dependencies=[Depends(require_permission("unit.read"))],
)
async def list_units(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: UnitService = Depends(get_unit_service),
) -> ApiResponse[list[UnitResponse]]:
    units = await service.list_units(
        skip=skip,
        limit=limit,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(
        data=units,
        message="Units retrieved successfully.",
    )


@router.get(
    "/{unit_id}",
    response_model=ApiResponse[UnitResponse],
    dependencies=[Depends(require_permission("unit.read"))],
)
async def get_unit(
    unit_id: UUID,
    service: UnitService = Depends(get_unit_service),
) -> ApiResponse[UnitResponse]:
    unit = await service.get_unit(unit_id)
    return success_response(
        data=unit,
        message="Unit retrieved successfully.",
    )


@router.post(
    "",
    response_model=ApiResponse[UnitResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_unit(
    payload: UnitCreateRequest,
    token: TokenPayload = Depends(require_permission("unit.create")),
    service: UnitService = Depends(get_unit_service),
) -> ApiResponse[UnitResponse]:
    unit = await service.create_unit(
        payload,
        create_by=token.sub,
        company_code=token.company_code,
    )
    return success_response(
        data=unit,
        message="Unit created successfully.",
    )


@router.patch(
    "/{unit_id}",
    response_model=ApiResponse[UnitResponse],
    dependencies=[Depends(require_permission("unit.update"))],
)
async def update_unit(
    unit_id: UUID,
    payload: UnitUpdateRequest,
    service: UnitService = Depends(get_unit_service),
) -> ApiResponse[UnitResponse]:
    unit = await service.update_unit(unit_id, payload)
    return success_response(
        data=unit,
        message="Unit updated successfully.",
    )


@router.delete(
    "/{unit_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_permission("unit.delete"))],
)
async def delete_unit(
    unit_id: UUID,
    service: UnitService = Depends(get_unit_service),
) -> None:
    await service.delete_unit(unit_id)
