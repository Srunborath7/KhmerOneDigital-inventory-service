from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.product.model import Product
from app.repositories.base.base_repository import BaseRepository


class ProductRepository(BaseRepository[Product]):
    """Repository for Product persistence."""

    def __init__(self, db: AsyncSession) -> None:
        super().__init__(Product, db)

    async def get_active_by_id(self, product_id: UUID) -> Product | None:
        stmt = select(Product).where(
            Product.id == product_id,
            Product.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_sku(self, sku: str) -> Product | None:
        stmt = select(Product).where(
            Product.sku == sku,
            Product.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_barcode(self, barcode: str) -> Product | None:
        stmt = select(Product).where(
            Product.barcode == barcode,
            Product.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Product | None:
        stmt = select(Product).where(
            Product.name == name,
            Product.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_active(
        self,
        skip: int = 0,
        limit: int = 100,
        category_id: UUID | None = None,
        unit_id: UUID | None = None,
        branch_id: UUID | None = None,
        product_type: str | None = None,
        is_active: bool | None = None,
        search: str | None = None,
        company_code: str | None = None,
    ) -> list[Product]:
        stmt = select(Product).where(Product.deleted_at.is_(None))
        if category_id is not None:
            stmt = stmt.where(Product.category_id == category_id)
        if unit_id is not None:
            stmt = stmt.where(Product.unit_id == unit_id)
        if branch_id is not None:
            stmt = stmt.where(Product.branch_id == branch_id)
        if product_type is not None:
            stmt = stmt.where(Product.product_type == product_type)
        if is_active is not None:
            stmt = stmt.where(Product.is_active.is_(is_active))
        if company_code is not None:
            stmt = stmt.where(Product.company_code == company_code)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Product.name.ilike(pattern),
                    Product.sku.ilike(pattern),
                    Product.barcode.ilike(pattern),
                )
            )

        stmt = stmt.order_by(Product.name.asc()).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def _get_next_sequence(self, column, prefix: str) -> str:
        stmt = (
            select(column)
            .where(column.like(f"{prefix}%"))
            .order_by(column.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        last_val = result.scalar_one_or_none()
        if not last_val:
            return f"{prefix}0001"

        suffix = last_val[len(prefix) :]
        next_num = int(suffix) + 1 if suffix.isdigit() else 1
        return f"{prefix}{next_num:04d}"

    async def get_next_sequence_sku(self, prefix: str = "SKU-") -> str:
        return await self._get_next_sequence(Product.sku, prefix)

    async def get_next_sequence_barcode(self, prefix: str = "BC-") -> str:
        return await self._get_next_sequence(Product.barcode, prefix)

    async def soft_delete(self, product: Product) -> None:
        product.deleted_at = datetime.now(timezone.utc)
        product.is_active = False
        await self.db.commit()
