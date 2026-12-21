from uuid import UUID

from app.core.exception import NotFoundException, ConflictException

from app.services.base.base_service import BaseService
from app.repositories.brand_repository import BrandRepository
from app.domain.brand.model import Brand
from app.domain.brand.schema import BrandCreateRequest, BrandUpdateRequest

class BrandService(BaseService[Brand, BrandRepository]):
    """Business logic for brand management."""
    def __init__(self, repo: BrandRepository) -> None:
        super().__init__(repo, entity_name="Brands")

    async def get_brand(self, brand_id: UUID) -> Brand:
        brand = await self.repo.get_active_by_id(brand_id)
        if brand is None:
            raise NotFoundException("Brand not found.")
        return brand

    async def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None
    ) -> list[Brand]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            is_active=is_active,
            company_code=company_code
        )

    async def create_brand(
        self,
        payload: BrandCreateRequest,
        create_by: UUID,
        company_code: str | None = None
    ) -> Brand:
        if await self.repo.get_by_name(payload.name) is not None:
            raise ConflictException("Brand name already exists.")
        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        brand = Brand(**data)
        return await self.repo.create(brand)

    async def update_brand(
        self,
        brand_id: UUID,
        payload: BrandUpdateRequest
    ) -> Brand:
        brand = await self.get_brand(brand_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] != brand.name:
            if await self.repo.get_by_name(data["name"]) is not None:
                raise ConflictException("Brand name already exists.")
        return await self.repo.update(brand, data)

    async def delete_brand(self, brand_id: UUID) -> None:
        brand = await self.get_brand(brand_id)
        await self.repo.soft_delete(brand)