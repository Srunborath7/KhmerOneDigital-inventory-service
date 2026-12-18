from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.unit.model import Unit
from app.repositories.base.base_repository import BaseRepository


class UnitRepository(BaseRepository[Unit]):
    """Repository for Unit persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Unit, db)

    async def get_active_by_id(self, unit_id: UUID) -> Unit | None:
        stmt = select(Unit).where(
            Unit.id == unit_id,
            Unit.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Unit | None:
        stmt = select(Unit).where(
            Unit.name == name,
            Unit.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_symbol(self, symbol: str) -> Unit | None:
        stmt = select(Unit).where(
            Unit.symbol == symbol,
            Unit.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Unit]:
        stmt = select(Unit).where(Unit.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(Unit.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Unit.company_code == company_code)
        stmt = stmt.order_by(Unit.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, unit: Unit) -> None:
        unit.deleted_at = datetime.now(timezone.utc)
        unit.is_active = False
        await self.db.commit()
