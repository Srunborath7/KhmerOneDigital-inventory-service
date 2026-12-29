import httpx
from fastapi import HTTPException, status

from app.core.config import settings


async def upload_file_to_storage(
    *,
    company_code: str,
    filename: str,
    content: bytes,
    content_type: str,
    category: str = "product",
) -> int:
    """Upload a file to KhmerOneDigital-storage-service and return its object ID."""
    url = f"{settings.STORAGE_SERVICE_URL.rstrip('/')}/api/v1/internal/storage/by-code/{company_code}"
    headers = {"X-Internal-API-Key": settings.INTERNAL_API_KEY}
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                url,
                params={"category": category},
                headers=headers,
                files={"file": (filename, content, content_type)},
            )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Storage service unavailable: {exc}",
        ) from exc

    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Storage service upload failed ({response.status_code}).",
        )

    payload = response.json()
    file_id = (payload.get("data") or {}).get("id")
    if file_id is None:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Storage service returned an invalid response.",
        )
    return int(file_id)


async def download_file_from_storage(
    *,
    file_id: int,
    company_code: str,
) -> tuple[bytes, str]:
    """Download a file from KhmerOneDigital-storage-service, returning (bytes, content_type)."""
    url = f"{settings.STORAGE_SERVICE_URL.rstrip('/')}/api/v1/internal/storage/{file_id}/download"
    headers = {"X-Internal-API-Key": settings.INTERNAL_API_KEY}
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                url,
                params={"company_code": company_code},
                headers=headers,
            )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Storage service unavailable: {exc}",
        ) from exc

    if response.status_code == status.HTTP_404_NOT_FOUND:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product image not found.",
        )
    if response.status_code >= 400:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Storage service download failed ({response.status_code}).",
        )

    content_type = response.headers.get("content-type", "application/octet-stream")
    return response.content, content_type
