from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.product_detail.schema import (
    ProductDetailCreateRequest,
    ProductDetailResponse,
    ProductDetailUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.brand_repository import BrandRepository
from app.repositories.product_detail_repository import ProductDetailRepository
from app.repositories.product_repository import ProductRepository
from app.services.product_detail_service import ProductDetailService

router = APIRouter(prefix="/product-details", tags=["Product Details"])


def get_product_detail_service(
    db: AsyncSession = Depends(get_db),
) -> ProductDetailService:
    return ProductDetailService(
        repo=ProductDetailRepository(db),
        product_repo=ProductRepository(db),
        brand_repo=BrandRepository(db),
    )


@router.get("", response_model=ApiResponse[list[ProductDetailResponse]], dependencies=[Depends(require_permission("product.read"))])
async def list_product_details(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    product_id: UUID | None = Query(default=None),
    brand_id: UUID | None = Query(default=None),
    origin_country: str | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    search: str | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: ProductDetailService = Depends(get_product_detail_service),
) -> ApiResponse[list[ProductDetailResponse]]:
    details = await service.list_details(
        skip=skip,
        limit=limit,
        product_id=product_id,
        brand_id=brand_id,
        origin_country=origin_country,
        is_active=is_active,
        search=search,
        company_code=company_code,
    )
    return success_response(data=details, message="Product details retrieved successfully.")


@router.get("/by-product/{product_id}", response_model=ApiResponse[ProductDetailResponse], dependencies=[Depends(require_permission("product.read"))])
async def get_product_detail_by_product(
    product_id: UUID,
    service: ProductDetailService = Depends(get_product_detail_service),
) -> ApiResponse[ProductDetailResponse]:
    detail = await service.get_detail_by_product(product_id)
    return success_response(data=detail, message="Product detail retrieved successfully.")


@router.get("/{detail_id}", response_model=ApiResponse[ProductDetailResponse], dependencies=[Depends(require_permission("product.read"))])
async def get_product_detail(
    detail_id: UUID,
    service: ProductDetailService = Depends(get_product_detail_service),
) -> ApiResponse[ProductDetailResponse]:
    detail = await service.get_detail(detail_id)
    return success_response(data=detail, message="Product detail retrieved successfully.")


@router.post("", response_model=ApiResponse[ProductDetailResponse], status_code=status.HTTP_201_CREATED)
async def create_product_detail(
    payload: ProductDetailCreateRequest,
    token: TokenPayload = Depends(require_permission("product.create")),
    company_code: str | None = Depends(get_company_code),
    service: ProductDetailService = Depends(get_product_detail_service),
) -> ApiResponse[ProductDetailResponse]:
    detail = await service.create_detail(
        payload,
        create_by=token.sub,
        company_code=company_code or token.company_code,
    )
    return success_response(data=detail, message="Product detail created successfully.")


@router.put("/by-product/{product_id}", response_model=ApiResponse[ProductDetailResponse])
async def upsert_product_detail_by_product(
    product_id: UUID,
    payload: ProductDetailUpdateRequest,
    token: TokenPayload = Depends(require_permission("product.update")),
    company_code: str | None = Depends(get_company_code),
    service: ProductDetailService = Depends(get_product_detail_service),
) -> ApiResponse[ProductDetailResponse]:
    detail = await service.upsert_by_product(
        product_id=product_id,
        payload=payload,
        create_by=token.sub,
        company_code=company_code or token.company_code,
    )
    return success_response(data=detail, message="Product detail saved successfully.")


@router.patch("/{detail_id}", response_model=ApiResponse[ProductDetailResponse], dependencies=[Depends(require_permission("product.update"))])
async def update_product_detail(
    detail_id: UUID,
    payload: ProductDetailUpdateRequest,
    service: ProductDetailService = Depends(get_product_detail_service),
) -> ApiResponse[ProductDetailResponse]:
    detail = await service.update_detail(detail_id, payload)
    return success_response(data=detail, message="Product detail updated successfully.")


@router.delete("/{detail_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("product.delete"))])
async def delete_product_detail(
    detail_id: UUID,
    service: ProductDetailService = Depends(get_product_detail_service),
) -> None:
    await service.delete_detail(detail_id)
