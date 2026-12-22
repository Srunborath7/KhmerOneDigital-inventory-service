from uuid import UUID

from app.core.exception import ConflictException, NotFoundException
from app.domain.product_detail.model import ProductDetail
from app.domain.product_detail.schema import (
    ProductDetailCreateRequest,
    ProductDetailUpdateRequest,
)
from app.repositories.brand_repository import BrandRepository
from app.repositories.product_detail_repository import ProductDetailRepository
from app.repositories.product_repository import ProductRepository
from app.services.base.base_service import BaseService


class ProductDetailService(BaseService[ProductDetail, ProductDetailRepository]):
    """Business logic for ProductDetail management."""

    def __init__(
        self,
        repo: ProductDetailRepository,
        product_repo: ProductRepository | None = None,
        brand_repo: BrandRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="ProductDetail")
        self.product_repo = product_repo
        self.brand_repo = brand_repo

    async def get_detail(self, detail_id: UUID) -> ProductDetail:
        detail = await self.repo.get_active_by_id(detail_id)
        if detail is None:
            raise NotFoundException("Product detail not found.")
        return detail

    async def get_detail_by_product(self, product_id: UUID) -> ProductDetail:
        detail = await self.repo.get_by_product_id(product_id)
        if detail is None:
            raise NotFoundException("Product detail not found for this product.")
        return detail

    async def list_details(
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
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            product_id=product_id,
            brand_id=brand_id,
            origin_country=origin_country,
            is_active=is_active,
            search=search,
            company_code=company_code,
        )

    async def create_detail(
        self,
        payload: ProductDetailCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> ProductDetail:
        product = None
        if self.product_repo is not None:
            product = await self.product_repo.get_active_by_id(payload.product_id)
            if product is None:
                raise NotFoundException("Product not found.")

        if payload.brand_id is not None and self.brand_repo is not None:
            if await self.brand_repo.get_active_by_id(payload.brand_id) is None:
                raise NotFoundException("Brand not found.")

        if await self.repo.get_by_product_id(payload.product_id) is not None:
            raise ConflictException(
                "Product detail already exists for this product."
            )

        data = payload.model_dump()
        for field in ("model_number", "manufacturer", "origin_country", "notes"):
            if isinstance(data.get(field), str):
                data[field] = data[field].strip() or None
        data["create_by"] = create_by
        data["company_code"] = company_code or (
            product.company_code if product is not None else None
        )
        detail = ProductDetail(**data)
        return await self.repo.create(detail)

    async def update_detail(
        self,
        detail_id: UUID,
        payload: ProductDetailUpdateRequest,
    ) -> ProductDetail:
        detail = await self.get_detail(detail_id)
        data = payload.model_dump(exclude_unset=True)

        if "brand_id" in data and data["brand_id"] is not None and self.brand_repo is not None:
            if await self.brand_repo.get_active_by_id(data["brand_id"]) is None:
                raise NotFoundException("Brand not found.")

        for field in ("model_number", "manufacturer", "origin_country", "notes"):
            if field in data and isinstance(data[field], str):
                data[field] = data[field].strip() or None

        return await self.repo.update(detail, data)

    async def upsert_by_product(
        self,
        product_id: UUID,
        payload: ProductDetailUpdateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> ProductDetail:
        existing = await self.repo.get_by_product_id(product_id)
        if existing is not None:
            return await self.update_detail(existing.id, payload)

        create_payload = ProductDetailCreateRequest(
            product_id=product_id,
            **payload.model_dump(exclude_unset=True),
        )
        return await self.create_detail(
            create_payload,
            create_by=create_by,
            company_code=company_code,
        )

    async def delete_detail(self, detail_id: UUID) -> None:
        detail = await self.get_detail(detail_id)
        await self.repo.soft_delete(detail)
