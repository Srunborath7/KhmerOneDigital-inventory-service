from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.response import ApiResponse, success_response
from app.core.security import TokenPayload, require_permission
from app.domain.product.schema import (
    ProductCreateRequest,
    ProductResponse,
    ProductType,
    ProductUpdateRequest,
)
from app.modules.organization import get_company_code
from app.repositories.category_repository import CategoryRepository
from app.repositories.inventory_setting_repository import InventorySettingRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.unit_repository import UnitRepository
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_IMAGE_BYTES = 5 * 1024 * 1024
PRODUCT_UPLOAD_DIR = Path("uploads/products")


def get_product_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    return ProductService(
        repo=ProductRepository(db),
        category_repo=CategoryRepository(db),
        unit_repo=UnitRepository(db),
        setting_repo=InventorySettingRepository(db),
    )


@router.post(
    "/upload-image",
    response_model=ApiResponse[dict[str, str]],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_permission("product.create"))],
)
async def upload_product_image(
    request: Request,
    file: UploadFile = File(...),
) -> ApiResponse[dict[str, str]]:
    """Upload a product image and return its public URL."""
    content_type = (file.content_type or "").lower()
    ext = ALLOWED_IMAGE_TYPES.get(content_type)
    if not ext:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Allowed: JPG, PNG, WEBP, GIF.",
        )

    content = await file.read()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty.",
        )
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image must be 5 MB or smaller.",
        )

    PRODUCT_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid4().hex}{ext}"
    (PRODUCT_UPLOAD_DIR / filename).write_bytes(content)

    base = str(request.base_url).rstrip("/")
    return success_response(
        data={"url": f"{base}/uploads/products/{filename}"},
        message="Product image uploaded successfully.",
    )


@router.get("", response_model=ApiResponse[list[ProductResponse]], dependencies=[Depends(require_permission("product.read"))])
async def list_products(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    category_id: UUID | None = Query(default=None),
    unit_id: UUID | None = Query(default=None),
    branch_id: UUID | None = Query(default=None),
    product_type: ProductType | None = Query(default=None),
    is_active: bool | None = Query(default=None),
    search: str | None = Query(default=None),
    company_code: str | None = Depends(get_company_code),
    service: ProductService = Depends(get_product_service),
) -> ApiResponse[list[ProductResponse]]:
    products = await service.list_products(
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
    return success_response(data=products, message="Products retrieved successfully.")


@router.get("/{product_id}", response_model=ApiResponse[ProductResponse], dependencies=[Depends(require_permission("product.read"))])
async def get_product(
    product_id: UUID,
    service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponse]:
    product = await service.get_product(product_id)
    return success_response(data=product, message="Product retrieved successfully.")


@router.post("", response_model=ApiResponse[ProductResponse], status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreateRequest,
    token: TokenPayload = Depends(require_permission("product.create")),
    company_code: str | None = Depends(get_company_code),
    service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponse]:
    product = await service.create_product(
        payload,
        create_by=token.sub,
        company_code=company_code or token.company_code,
    )
    return success_response(data=product, message="Product created successfully.")


@router.patch("/{product_id}", response_model=ApiResponse[ProductResponse], dependencies=[Depends(require_permission("product.update"))])
async def update_product(
    product_id: UUID,
    payload: ProductUpdateRequest,
    service: ProductService = Depends(get_product_service),
) -> ApiResponse[ProductResponse]:
    product = await service.update_product(product_id, payload)
    return success_response(data=product, message="Product updated successfully.")


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_permission("product.delete"))])
async def delete_product(
    product_id: UUID,
    service: ProductService = Depends(get_product_service),
) -> None:
    await service.delete_product(product_id)
