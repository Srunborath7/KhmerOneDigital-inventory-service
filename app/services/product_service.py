from uuid import UUID

from app.core.exception import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.domain.product.model import Product
from app.domain.product.schema import ProductCreateRequest, ProductUpdateRequest
from app.repositories.category_repository import CategoryRepository
from app.repositories.inventory_setting_repository import InventorySettingRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.unit_repository import UnitRepository
from app.services.base.base_service import BaseService


class ProductService(BaseService[Product, ProductRepository]):
    """Business logic for Product management."""

    def __init__(
        self,
        repo: ProductRepository,
        category_repo: CategoryRepository | None = None,
        unit_repo: UnitRepository | None = None,
        setting_repo: InventorySettingRepository | None = None,
    ) -> None:
        super().__init__(repo, entity_name="Product")
        self.category_repo = category_repo
        self.unit_repo = unit_repo
        self.setting_repo = setting_repo

    async def _validate_relations(
        self,
        category_id: UUID | None = None,
        unit_id: UUID | None = None,
    ) -> None:
        if category_id is not None and self.category_repo is not None:
            if await self.category_repo.get_active_by_id(category_id) is None:
                raise BadRequestException("Category not found.")
        if unit_id is not None and self.unit_repo is not None:
            if await self.unit_repo.get_active_by_id(unit_id) is None:
                raise BadRequestException("Unit not found.")

    async def get_product(self, product_id: UUID) -> Product:
        product = await self.repo.get_active_by_id(product_id)
        if product is None:
            raise NotFoundException("Product not found.")
        return product

    async def list_products(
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
        return await self.repo.list_active(
            skip=skip,
            limit=limit,
            category_id=category_id,
            unit_id=unit_id,
            branch_id=branch_id,
            product_type=product_type,
            is_active=is_active,
            search=search,
            company_code=company_code,
        )

    async def create_product(
        self,
        payload: ProductCreateRequest,
        create_by: UUID,
        company_code: str | None = None,
    ) -> Product:
        await self._validate_relations(
            category_id=payload.category_id,
            unit_id=payload.unit_id,
        )

        setting = (
            await self.setting_repo.get_effective(
                company_code=company_code,
                branch_id=payload.branch_id,
            )
            if self.setting_repo is not None
            else None
        )

        data = payload.model_dump()

        # SKU resolution (manual or auto-generated from InventorySetting)
        sku = (payload.sku or "").strip()
        if sku:
            if await self.repo.get_by_sku(sku) is not None:
                raise ConflictException("Product SKU already exists.")
            data["sku"] = sku
        else:
            auto_sku = setting.auto_generate_sku if setting is not None else True
            if not auto_sku:
                raise BadRequestException(
                    "SKU is required when auto_generate_sku is disabled."
                )
            sku_prefix = setting.sku_prefix if setting is not None else "SKU-"
            data["sku"] = await self.repo.get_next_sequence_sku(prefix=sku_prefix)

        # Barcode resolution (manual or auto-generated from InventorySetting)
        barcode = (payload.barcode or "").strip() if payload.barcode else None
        if barcode:
            if await self.repo.get_by_barcode(barcode) is not None:
                raise ConflictException("Product barcode already exists.")
            data["barcode"] = barcode
        elif setting is not None and setting.auto_generate_barcode:
            data["barcode"] = await self.repo.get_next_sequence_barcode(
                prefix=setting.barcode_prefix
            )
        else:
            data["barcode"] = None

        # Inherit tracking defaults from InventorySetting if not explicitly provided
        if setting is not None:
            if "track_batch" not in payload.model_fields_set:
                data["track_batch"] = setting.require_batch_tracking
            if "track_expiry" not in payload.model_fields_set:
                data["track_expiry"] = setting.require_expiry_date
            if "track_serial" not in payload.model_fields_set:
                data["track_serial"] = setting.require_serial_number

        data["create_by"] = create_by
        data["company_code"] = company_code
        product = Product(**data)
        return await self.repo.create(product)

    async def update_product(
        self,
        product_id: UUID,
        payload: ProductUpdateRequest,
    ) -> Product:
        product = await self.get_product(product_id)
        data = payload.model_dump(exclude_unset=True)

        await self._validate_relations(
            category_id=data.get("category_id"),
            unit_id=data.get("unit_id"),
        )

        if "sku" in data and data["sku"] is not None:
            sku = data["sku"].strip()
            if not sku:
                raise BadRequestException("SKU cannot be empty.")
            if sku != product.sku and await self.repo.get_by_sku(sku) is not None:
                raise ConflictException("Product SKU already exists.")
            data["sku"] = sku

        if "barcode" in data:
            barcode = data["barcode"].strip() if data["barcode"] else None
            if (
                barcode is not None
                and barcode != product.barcode
                and await self.repo.get_by_barcode(barcode) is not None
            ):
                raise ConflictException("Product barcode already exists.")
            data["barcode"] = barcode

        return await self.repo.update(product, data)

    async def delete_product(self, product_id: UUID) -> None:
        product = await self.get_product(product_id)
        await self.repo.soft_delete(product)
