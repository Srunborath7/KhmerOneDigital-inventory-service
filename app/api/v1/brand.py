from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.organization import get_company_code
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission

from app.domain.brand.model import Brand
from app.domain.brand.schema import BrandResponse, BrandCreateRequest, BrandUpdateRequest
from app.services.brand_service import BrandService
from app.repositories.brand_repository import BrandRepository


router = APIRouter(prefix="/brands", tags=["Brands"])

def get_brand_service(db: AsyncSession = Depends(get_db)) -> BrandService:
    return BrandService(BrandRepository(db))


@router.get("", response_model=ApiResponse[list[BrandResponse]], dependencies=[Depends(require_permission("brands.read"))])
async def list_brands(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: BrandService = Depends(get_brand_service)
) -> ApiResponse[list[BrandResponse]]:
    brand = await service.list_all(
        skip=skip,
        limit=limit,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(data=brand, message="Brands retrieved successfully.")


@router.get("/{brand_id}", response_model=ApiResponse[BrandResponse], dependencies=[Depends(require_permission("brands.read"))])
async def get_brand(
    brand_id: UUID,
    service: BrandService = Depends(get_brand_service)
) -> ApiResponse[BrandResponse]:
    brand = await service.get_brand(brand_id)
    return success_response(data=brand, message="Brand retrieved successfully.")


@router.post("", response_model=ApiResponse[BrandResponse], status_code=status.HTTP_201_CREATED)
async def create_brand(
    payload: BrandCreateRequest,
    token: TokenPayload = Depends(require_permission("brands.create")),
    service: BrandService = Depends(get_brand_service)
) -> ApiResponse[BrandResponse]:
    brand = await service.create_brand(
        payload,
        create_by=token.sub,
        company_code=token.company_code
    )
    return success_response(data=brand, message="Brand created successfully.")


@router.patch("/{brand_id}", response_model=ApiResponse[BrandResponse], dependencies=[Depends(require_permission("brands.update"))])
async def update_brand(
    brand_id: UUID,
    payload: BrandUpdateRequest,
    service: BrandService = Depends(get_brand_service)
) -> ApiResponse[BrandResponse]:
    brand = await service.update_brand(brand_id, payload)
    return success_response(data=brand, message="Brand Update successfully.")


@router.delete("/{brand_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("brands.delete"))])
async def delete_brand(
    brand_id: UUID,
    service: BrandService = Depends(get_brand_service)
) -> None:
    await service.delete_brand(brand_id)
