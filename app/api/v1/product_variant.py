from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.product_variant.schema import (
    ProductVariantCreateRequest,
    ProductVariantResponse,
    ProductVariantUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.product_repository import ProductRepository
from app.repositories.product_variant_repository import ProductVariantRepository
from app.services.product_variant_service import ProductVariantService

router = APIRouter(prefix="/product-variants", tags=["Product Variants"])


def get_product_variant_service(
    db: AsyncSession = Depends(get_db),
) -> ProductVariantService:
    return ProductVariantService(
        repo=ProductVariantRepository(db),
        product_repo=ProductRepository(db),
    )


@router.get("", response_model=ApiResponse[list[ProductVariantResponse]], dependencies=[Depends(require_permission("product.read"))])
async def list_product_variants(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    product_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    search: str | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: ProductVariantService = Depends(get_product_variant_service),
) -> ApiResponse[list[ProductVariantResponse]]:
    variants = await service.list_variants(
        skip=skip,
        limit=limit,
        product_id=product_id,
        is_active=is_active,
        search=search,
        company_code=company_code,
    )
    return success_response(data=variants, message="Product variants retrieved successfully.")


@router.get("/{variant_id}", response_model=ApiResponse[ProductVariantResponse], dependencies=[Depends(require_permission("product.read"))])
async def get_product_variant(
    variant_id: UUID,
    service: ProductVariantService = Depends(get_product_variant_service),
) -> ApiResponse[ProductVariantResponse]:
    variant = await service.get_variant(variant_id)
    return success_response(data=variant, message="Product variant retrieved successfully.")


@router.post("", response_model=ApiResponse[ProductVariantResponse], status_code=status.HTTP_201_CREATED)
async def create_product_variant(
    payload: ProductVariantCreateRequest,
    token: TokenPayload = Depends(require_permission("product.create")),
    company_code: str | None = Depends(get_company_code),
    service: ProductVariantService = Depends(get_product_variant_service),
) -> ApiResponse[ProductVariantResponse]:
    variant = await service.create_variant(
        payload,
        create_by=token.sub,
        company_code=company_code or token.company_code,
    )
    return success_response(data=variant, message="Product variant created successfully.")


@router.patch("/{variant_id}", response_model=ApiResponse[ProductVariantResponse], dependencies=[Depends(require_permission("product.update"))])
async def update_product_variant(
    variant_id: UUID,
    payload: ProductVariantUpdateRequest,
    service: ProductVariantService = Depends(get_product_variant_service),
) -> ApiResponse[ProductVariantResponse]:
    variant = await service.update_variant(variant_id, payload)
    return success_response(data=variant, message="Product variant updated successfully.")


@router.delete("/{variant_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("product.delete"))])
async def delete_product_variant(
    variant_id: UUID,
    service: ProductVariantService = Depends(get_product_variant_service),
) -> None:
    await service.delete_variant(variant_id)
