from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base.base_repository import BaseRepository
from app.domain.brand.model import Brand


class BrandRepository(BaseRepository[Brand]):
    """Repository for brand persistence."""
    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Brand, db)

    async def get_active_by_id(self, brand_id: UUID) -> Brand | None:
        stmt = select(Brand).where(
            Brand.id == brand_id,
            Brand.deleted_at.is_(None)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Brand | None:
        stmt = select(Brand).where(
            Brand.name == name,
            Brand.deleted_at.is_(None)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active:bool | None = None,
        company_code: str | None = None
    ) -> list[Brand]:
        stmt = select(Brand).where(Brand.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(Brand.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Brand.company_code == company_code)
        stmt = stmt.order_by(Brand.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, brand: Brand) -> None:
        brand.deleted_at = datetime.now(timezone.utc)
        brand.is_active = False
        await self.db.commit()