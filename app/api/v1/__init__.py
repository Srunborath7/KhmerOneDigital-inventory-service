from fastapi import APIRouter

from app.api.v1 import category, inventory_setting, unit

router = APIRouter(prefix="/api/v1")
router.include_router(category.router)
router.include_router(inventory_setting.router)
router.include_router(unit.router)

__all__ = ["router", "category", "inventory_setting", "unit"]
