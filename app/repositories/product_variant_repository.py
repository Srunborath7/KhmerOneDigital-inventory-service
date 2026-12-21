from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.product_variant.model import ProductVariant
from app.repositories.base.base_repository import BaseRepository


class ProductVariantRepository(BaseRepository[ProductVariant]):
    """Repository for ProductVariant persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(ProductVariant, db)

    async def get_active_by_id(self, variant_id: UUID) -> ProductVariant | None:
        stmt = select(ProductVariant).where(
            ProductVariant.id == variant_id,
            ProductVariant.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_product_and_name(
        self, product_id: UUID, name: str
    ) -> ProductVariant | None:
        stmt = select(ProductVariant).where(
            ProductVariant.product_id == product_id,
            ProductVariant.name == name,
            ProductVariant.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: UUID | None = None,
        is_active: bool | None = None,
        search: str | None = None,
        company_code: str | None = None,
    ) -> list[ProductVariant]:
        stmt = select(ProductVariant).where(ProductVariant.deleted_at.is_(None))
        if product_id is not None:
            stmt = stmt.where(ProductVariant.product_id == product_id)
        if is_active is not None:
            stmt = stmt.where(ProductVariant.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(ProductVariant.company_code == company_code)
        if search and search.strip():
            stmt = stmt.where(ProductVariant.name.ilike(f"%{search.strip()}%"))

        stmt = stmt.order_by(ProductVariant.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, variant: ProductVariant) -> None:
        variant.deleted_at = datetime.now(timezone.utc)
        variant.is_active = False
        await self.db.commit()
