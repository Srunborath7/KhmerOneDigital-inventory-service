from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.category.schema import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.category_repository import CategoryRepository
from app.services.category_service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


def get_category_service(db: AsyncSession = Depends(get_db)) -> CategoryService:
    return CategoryService(CategoryRepository(db))


@router.get("", response_model=ApiResponse[list[CategoryResponse]], dependencies=[Depends(require_permission("categories.read"))])
async def list_categories(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    is_active: bool | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: CategoryService = Depends(get_category_service),
) -> ApiResponse[list[CategoryResponse]]:
    categories = await service.list_categories(
        skip=skip,
        limit=limit,
        is_active=is_active,
        company_code=company_code,
    )
    return success_response(data=categories, message="Categories retrieved successfully.")


@router.get("/{category_id}", response_model=ApiResponse[CategoryResponse], dependencies=[Depends(require_permission("categories.read"))])
async def get_category(
    category_id: UUID,
    service: CategoryService = Depends(get_category_service),
) -> ApiResponse[CategoryResponse]:
    category = await service.get_category(category_id)
    return success_response(data=category, message="Category retrieved successfully.")


@router.post("", response_model=ApiResponse[CategoryResponse], status_code=status.HTTP_201_CREATED)
async def create_category(
    payload: CategoryCreateRequest,
    token: TokenPayload = Depends(require_permission("categories.create")),
    service: CategoryService = Depends(get_category_service),
) -> ApiResponse[CategoryResponse]:
    category = await service.create_category(
        payload,
        create_by=token.sub,
        company_code=token.company_code,
    )
    return success_response(data=category, message="Category created successfully.")


@router.patch("/{category_id}", response_model=ApiResponse[CategoryResponse], dependencies=[Depends(require_permission("categories.update"))])
async def update_category(
    category_id: UUID,
    payload: CategoryUpdateRequest,
    service: CategoryService = Depends(get_category_service),
) -> ApiResponse[CategoryResponse]:
    category = await service.update_category(category_id, payload)
    return success_response(data=category, message="Category updated successfully.")


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("categories.delete"))])
async def delete_category(
    category_id: UUID,
    service: CategoryService = Depends(get_category_service),
) -> None:
    await service.delete_category(category_id)
