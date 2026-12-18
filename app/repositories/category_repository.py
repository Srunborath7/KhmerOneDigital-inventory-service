from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.category.model import Category
from app.repositories.base.base_repository import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    """Repository for Category persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Category, db)

    async def get_active_by_id(self, category_id: UUID) -> Category | None:
        stmt = select(Category).where(
            Category.id == category_id,
            Category.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Category | None:
        stmt = select(Category).where(
            Category.name == name,
            Category.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Category]:
        stmt = select(Category).where(Category.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(Category.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Category.company_code == company_code)
        stmt = stmt.order_by(Category.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, category: Category) -> None:
        category.deleted_at = datetime.now(timezone.utc)
        category.is_active = False
        await self.db.commit()


    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Category]:
        stmt = select(Category).where(Category.deleted_at.is_(None))
        if is_active is not None:
            stmt = stmt.where(Category.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Category.company_code == company_code)
        stmt = stmt.order_by(Category.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, category: Category) -> None:
        category.deleted_at = datetime.now(timezone.utc)
        category.is_active = False
        await self.db.commit()