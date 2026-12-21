from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.stock.schema import (
    StockCreateRequest,
    StockResponse,
    StockUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.product_repository import ProductRepository
from app.repositories.product_variant_repository import ProductVariantRepository
from app.repositories.stock_repository import StockRepository
from app.services.stock_service import StockService

router = APIRouter(prefix="/stocks", tags=["Stocks"])


def get_stock_service(db: AsyncSession = Depends(get_db)) -> StockService:
    return StockService(
        repo=StockRepository(db),
        product_repo=ProductRepository(db),
        variant_repo=ProductVariantRepository(db),
    )


@router.get("", response_model=ApiResponse[list[StockResponse]], dependencies=[Depends(require_permission("stock.read"))])
async def list_stocks(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    product_id: UUID | None = Query(default=None),
    variant_id: UUID | None = Query(default=None),
    warehouse_id: UUID | None = Query(default=None),
    branch_id: UUID | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    search: str | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: StockService = Depends(get_stock_service),
) -> ApiResponse[list[StockResponse]]:
    stocks = await service.list_stocks(
        skip=skip,
        limit=limit,
        product_id=product_id,
        variant_id=variant_id,
        warehouse_id=warehouse_id,
        branch_id=branch_id,
        is_active=is_active,
        search=search,
        company_code=company_code,
    )
    return success_response(data=stocks, message="Stocks retrieved successfully.")


@router.get("/{stock_id}", response_model=ApiResponse[StockResponse], dependencies=[Depends(require_permission("stock.read"))])
async def get_stock(
    stock_id: UUID,
    service: StockService = Depends(get_stock_service),
) -> ApiResponse[StockResponse]:
    stock = await service.get_stock(stock_id)
    return success_response(data=stock, message="Stock retrieved successfully.")


@router.post("", response_model=ApiResponse[StockResponse], status_code=status.HTTP_201_CREATED)
async def create_stock(
    payload: StockCreateRequest,
    token: TokenPayload = Depends(require_permission("stock.create")),
    company_code: str | None = Depends(get_company_code),
    service: StockService = Depends(get_stock_service),
) -> ApiResponse[StockResponse]:
    stock = await service.create_stock(
        payload,
        create_by=token.sub,
        company_code=company_code or token.company_code,
    )
    return success_response(data=stock, message="Stock created successfully.")


@router.patch("/{stock_id}", response_model=ApiResponse[StockResponse], dependencies=[Depends(require_permission("stock.update"))])
async def update_stock(
    stock_id: UUID,
    payload: StockUpdateRequest,
    service: StockService = Depends(get_stock_service),
) -> ApiResponse[StockResponse]:
    stock = await service.update_stock(stock_id, payload)
    return success_response(data=stock, message="Stock updated successfully.")


@router.delete("/{stock_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("stock.delete"))])
async def delete_stock(
    stock_id: UUID,
    service: StockService = Depends(get_stock_service),
) -> None:
    await service.delete_stock(stock_id)
