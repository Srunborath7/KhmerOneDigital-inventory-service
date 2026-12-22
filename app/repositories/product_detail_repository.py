from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.product_detail.model import ProductDetail
from app.repositories.base.base_repository import BaseRepository


class ProductDetailRepository(BaseRepository[ProductDetail]):
    """Repository for ProductDetail persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(ProductDetail, db)

    async def get_active_by_id(self, product_detail_id: UUID) -> ProductDetail | None:
        stmt = select(ProductDetail).where(
            ProductDetail.id == product_detail_id,
            ProductDetail.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_product_id(self, product_id: UUID) -> ProductDetail | None:
        stmt = select(ProductDetail).where(
            ProductDetail.product_id == product_id,
            ProductDetail.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: UUID | None = None,
        brand_id: UUID | None = None,
        origin_country: str | None = None,
        is_active: bool | None = None,
        search: str | None = None,
        company_code: str | None = None,
    ) -> list[ProductDetail]:
        stmt = select(ProductDetail).where(ProductDetail.deleted_at.is_(None))
        if product_id is not None:
            stmt = stmt.where(ProductDetail.product_id == product_id)
        if brand_id is not None:
            stmt = stmt.where(ProductDetail.brand_id == brand_id)
        if origin_country is not None:
            stmt = stmt.where(ProductDetail.origin_country == origin_country)
        if is_active is not None:
            stmt = stmt.where(ProductDetail.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(ProductDetail.company_code == company_code)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    ProductDetail.model_number.ilike(pattern),
                    ProductDetail.manufacturer.ilike(pattern),
                    ProductDetail.origin_country.ilike(pattern),
                    ProductDetail.notes.ilike(pattern),
                )
            )

        stmt = stmt.order_by(ProductDetail.created_at.desc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def soft_delete(self, detail: ProductDetail) -> None:
        detail.deleted_at = datetime.now(timezone.utc)
        detail.is_active = False
        await self.db.commit()
