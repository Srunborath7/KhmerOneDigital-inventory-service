from uuid import UUID

from app.core.exception import ConflictException, NotFoundException
from app.domain.product_variant.model import ProductVariant
from app.domain.product_variant.schema import (
    ProductVariantCreateRequest,
    ProductVariantUpdateRequest,
)
from app.repositories.product_repository import ProductRepository
from app.repositories.product_variant_repository import ProductVariantRepository
from app.services.base.base_service import BaseService


class ProductVariantService(BaseService[ProductVariant, ProductVariantRepository]):
    """Business logic for ProductVariant management."""

    def __init__(
        self,
        repo: ProductVariantRepository,
        product_repo: ProductRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="ProductVariant")
        self.product_repo = product_repo

    async def get_variant(self, variant_id: UUID) -> ProductVariant:
        variant = await self.repo.get_active_by_id(variant_id)
        if variant is None:
            raise NotFoundException("Product variant not found.")
        return variant

    async def list_variants(
        self,
        skip: int = 0,
        limit: int = 100,
        product_id: UUID | None = None,
        is_active: bool | None = None,
        search: str | None = None,
        company_code: str | None = None,
    ) -> list[ProductVariant]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            product_id=product_id,
            is_active=is_active,
            search=search,
            company_code=company_code,
        )

    async def create_variant(
        self,
        payload: ProductVariantCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> ProductVariant:
        product = None
        if self.product_repo is not None:
            product = await self.product_repo.get_active_by_id(payload.product_id)
            if product is None:
                raise NotFoundException("Product not found.")

        trimmed_name = payload.name.strip()
        if (
            await self.repo.get_by_product_and_name(payload.product_id, trimmed_name)
            is not None
        ):
            raise ConflictException(
                "Product variant name already exists for this product."
            )

        data = payload.model_dump()
        data["name"] = trimmed_name
        data["create_by"] = create_by
        data["company_code"] = company_code or (
            product.company_code if product is not None else None
        )
        variant = ProductVariant(**data)
        return await self.repo.create(variant)

    async def update_variant(
        self,
        variant_id: UUID,
        payload: ProductVariantUpdateRequest,
    ) -> ProductVariant:
        variant = await self.get_variant(variant_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] is not None:
            trimmed_name = data["name"].strip()
            data["name"] = trimmed_name
            if trimmed_name != variant.name:
                if (
                    await self.repo.get_by_product_and_name(
                        variant.product_id, trimmed_name
                    )
                    is not None
                ):
                    raise ConflictException(
                        "Product variant name already exists for this product."
                    )

        return await self.repo.update(variant, data)

    async def delete_variant(self, variant_id: UUID) -> None:
        variant = await self.get_variant(variant_id)
        await self.repo.soft_delete(variant)
