from fastapi import APIRouter

from app.api.v1 import category, inventory_setting, product, product_detail, product_variant, stock, unit, brand

router = APIRouter(prefix="/api/v1")
router.include_router(category.router)
router.include_router(brand.router)
router.include_router(inventory_setting.router)
router.include_router(product.router)
router.include_router(product_detail.router)
router.include_router(product_variant.router)
router.include_router(stock.router)
router.include_router(unit.router)

__all__ = [
    "router",
    "category",
    "brand",
    "inventory_setting",
    "product",
    "product_detail",
    "product_variant",
    "stock",
    "unit",
]
