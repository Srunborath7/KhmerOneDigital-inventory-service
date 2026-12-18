from uuid import UUID

from app.core.exception import ConflictException, NotFoundException
from app.domain.category.model import Category
from app.domain.category.schema import CategoryCreateRequest, CategoryUpdateRequest
from app.repositories.category_repository import CategoryRepository
from app.services.base.base_service import BaseService


class CategoryService(BaseService[Category, CategoryRepository]):
    """Business logic for Category management."""

    def __init__(self, repo: CategoryRepository) -> None:
        super().__init__(repo, entity_name="Category")

    async def get_category(self, category_id: UUID) -> Category:
        category = await self.repo.get_active_by_id(category_id)
        if category is None:
            raise NotFoundException("Category not found.")
        return category

    async def list_categories(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: bool | None = None,
        company_code: str | None = None,
    ) -> list[Category]:
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            is_active=is_active,
            company_code=company_code,
        )

    async def create_category(
        self,
        payload: CategoryCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Category:
        if await self.repo.get_by_name(payload.name) is not None:
            raise ConflictException("Category name already exists.")

        data = payload.model_dump()
        data["create_by"] = create_by
        data["company_code"] = company_code
        category = Category(**data)
        return await self.repo.create(category)

    async def update_category(
        self,
        category_id: UUID,
        payload: CategoryUpdateRequest,
    ) -> Category:
        category = await self.get_category(category_id)
        data = payload.model_dump(exclude_unset=True)

        if "name" in data and data["name"] != category.name:
            if await self.repo.get_by_name(data["name"]) is not None:
                raise ConflictException("Category name already exists.")

        return await self.repo.update(category, data)

    async def delete_category(self, category_id: UUID) -> None:
        category = await self.get_category(category_id)
        await self.repo.soft_delete(category)
