from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.stock.model import Stock
from app.repositories.base.base_repository import BaseRepository


class StockRepository(BaseRepository[Stock]):
    """Repository for Stock persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Stock, db)

    async def get_active_by_id(self, stock_id: UUID) -> Stock | None:
        stmt = select(Stock).where(
            Stock.id == stock_id,
            Stock.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_location(
        self,
        product_id: UUID,
        warehouse_id: UUID,
        variant_id: UUID | None = None,
        batch_number: str | None = None,
        serial_number: str | None = None,
    ) -> Stock | None:
        stmt = select(Stock).where(
            Stock.product_id == product_id,
            Stock.warehouse_id == warehouse_id,
            Stock.deleted_at.is_(None),
        )
        stmt = (
            stmt.where(Stock.variant_id == variant_id)
            if variant_id is not None
            else stmt.where(Stock.variant_id.is_(None))
        )
        stmt = (
            stmt.where(Stock.batch_number == batch_number)
            if batch_number is not None
            else stmt.where(Stock.batch_number.is_(None))
        )
        stmt = (
            stmt.where(Stock.serial_number == serial_number)
            if serial_number is not None
            else stmt.where(Stock.serial_number.is_(None))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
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
        stmt = select(Stock).where(Stock.deleted_at.is_(None))
        if product_id is not None:
            stmt = stmt.where(Stock.product_id == product_id)
        if variant_id is not None:
            stmt = stmt.where(Stock.variant_id == variant_id)
        if warehouse_id is not None:
            stmt = stmt.where(Stock.warehouse_id == warehouse_id)
        if branch_id is not None:
            stmt = stmt.where(Stock.branch_id == branch_id)
        if is_active is not None:
            stmt = stmt.where(Stock.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Stock.company_code == company_code)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Stock.batch_number.ilike(pattern),
                    Stock.serial_number.ilike(pattern),
                )
            )

        stmt = stmt.order_by(Stock.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, stock: Stock) -> None:
        stock.deleted_at = datetime.now(timezone.utc)
        stock.is_active = False
        await self.db.commit()