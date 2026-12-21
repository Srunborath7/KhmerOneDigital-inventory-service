from datetime import date
from decimal import Decimal
from uuid import UUID

from app.core.exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.domain.stock.model import Stock
from app.domain.stock.schema import StockCreateRequest, StockUpdateRequest
from app.repositories.product_repository import ProductRepository
from app.repositories.product_variant_repository import ProductVariantRepository
from app.repositories.stock_repository import StockRepository
from app.services.base.base_service import BaseService


class StockService(BaseService[Stock, StockRepository]):
    """Business logic for Stock management."""

    def __init__(
        self,
        repo: StockRepository,
        product_repo: ProductRepository | None = None,
        variant_repo: ProductVariantRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="Stock")
        self.product_repo = product_repo
        self.variant_repo = variant_repo

    async def _validate_relations(
        self,
        product_id: UUID,
        variant_id: UUID | None = None,
    ) -> None:
        if self.product_repo is not None:
            if await self.product_repo.get_active_by_id(product_id) is None:
                raise NotFoundException("Product not found.")
        if variant_id is not None and self.variant_repo is not None:
            variant = await self.variant_repo.get_active_by_id(variant_id)
            if variant is None:
                raise NotFoundException("Product variant not found.")
            if variant.product_id != product_id:
                raise BadRequestException(
                    "Product variant does not belong to the selected product."
                )

    @staticmethod
    def _validate_quantities_and_dates(
        quantity_on_hand: Decimal,
        quantity_reserved: Decimal,
        manufacture_date: date | None,
        expiry_date: date | None,
    ) -> None:
        if quantity_reserved > quantity_on_hand:
            raise BadRequestException(
                "Reserved quantity cannot exceed quantity on hand."
            )
        if (
            manufacture_date is not None
            and expiry_date is not None
            and expiry_date < manufacture_date
        ):
            raise BadRequestException(
                "Expiry date cannot be earlier than manufacture date."
            )

    async def get_stock(self, stock_id: UUID) -> Stock:
        stock = await self.repo.get_active_by_id(stock_id)
        if stock is None:
            raise NotFoundException("Stock record not found.")
        return stock

    async def list_stocks(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: UUID | None = None,
        variant_id: UUID | None = None,
        warehouse_id: UUID | None = None,
        branch_id: UUID | None = None,
        is_active: bool | None = None,
        search: str | None = None,
        company_code: str | None = None,
    ) -> list[Stock]:
        return await self.repo.list_active(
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

    async def create_stock(
        self,
        payload: StockCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Stock:
        await self._validate_relations(
            product_id=payload.product_id,
            variant_id=payload.variant_id,
        )
        self._validate_quantities_and_dates(
            quantity_on_hand=payload.quantity_on_hand,
            quantity_reserved=payload.quantity_reserved,
            manufacture_date=payload.manufacture_date,
            expiry_date=payload.expiry_date,
        )

        batch_number = (payload.batch_number or "").strip() or None
        serial_number = (payload.serial_number or "").strip() or None

        existing = await self.repo.get_by_location(
            product_id=payload.product_id,
            warehouse_id=payload.warehouse_id,
            variant_id=payload.variant_id,
            batch_number=batch_number,
            serial_number=serial_number,
        )
        if existing is not None:
            raise ConflictException(
                "Stock record already exists for this product and warehouse location."
            )

        data = payload.model_dump()
        data["batch_number"] = batch_number
        data["serial_number"] = serial_number
        data["create_by"] = create_by
        data["company_code"] = company_code
        stock = Stock(**data)
        return await self.repo.create(stock)

    async def update_stock(
        self,
        stock_id: UUID,
        payload: StockUpdateRequest,
    ) -> Stock:
        stock = await self.get_stock(stock_id)
        data = payload.model_dump(exclude_unset=True)

        if "batch_number" in data:
            data["batch_number"] = (data["batch_number"] or "").strip() or None
        if "serial_number" in data:
            data["serial_number"] = (data["serial_number"] or "").strip() or None

        next_variant_id = data.get("variant_id", stock.variant_id)
        if "variant_id" in data and data["variant_id"] is not None:
            await self._validate_relations(
                product_id=stock.product_id,
                variant_id=next_variant_id,
            )

        next_on_hand = data.get("quantity_on_hand", stock.quantity_on_hand)
        next_reserved = data.get("quantity_reserved", stock.quantity_reserved)
        next_mfg = data.get("manufacture_date", stock.manufacture_date)
        next_exp = data.get("expiry_date", stock.expiry_date)
        self._validate_quantities_and_dates(
            quantity_on_hand=next_on_hand,
            quantity_reserved=next_reserved,
            manufacture_date=next_mfg,
            expiry_date=next_exp,
        )

        next_warehouse_id = data.get("warehouse_id", stock.warehouse_id)
        next_batch = data.get("batch_number", stock.batch_number)
        next_serial = data.get("serial_number", stock.serial_number)
        if (
            next_variant_id != stock.variant_id
            or next_warehouse_id != stock.warehouse_id
            or next_batch != stock.batch_number
            or next_serial != stock.serial_number
        ):
            existing = await self.repo.get_by_location(
                product_id=stock.product_id,
                warehouse_id=next_warehouse_id,
                variant_id=next_variant_id,
                batch_number=next_batch,
                serial_number=next_serial,
            )
            if existing is not None and existing.id != stock.id:
                raise ConflictException(
                    "Stock record already exists for this product and warehouse location."
                )

        return await self.repo.update(stock, data)

    async def delete_stock(self, stock_id: UUID) -> None:
        stock = await self.get_stock(stock_id)
        await self.repo.soft_delete(stock)
