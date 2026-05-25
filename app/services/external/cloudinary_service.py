import hashlib
import time
from dataclasses import dataclass

import httpx
from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppError

settings = get_settings()


@dataclass(frozen=True)
class CloudinaryUploadResult:
    secure_url: str
    public_id: str
    bytes: int
    format: str | None = None


class CloudinaryService:
    def _ensure_configured(self) -> None:
        if not all(
            [
                settings.CLOUDINARY_CLOUD_NAME,
                settings.CLOUDINARY_API_KEY,
                settings.CLOUDINARY_API_SECRET,
            ]
        ):
            raise AppError(
                "Cloudinary is not configured.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                code="cloudinary_not_configured",
            )

    def _signature(self, params: dict[str, str | int]) -> str:
        sorted_payload = "&".join(f"{key}={value}" for key, value in sorted(params.items()))
        raw = f"{sorted_payload}{settings.CLOUDINARY_API_SECRET}"
        return hashlib.sha1(raw.encode("utf-8")).hexdigest()

    async def upload_image(
        self,
        *,
        content: bytes,
        filename: str,
        content_type: str,
        subfolder: str,
    ) -> CloudinaryUploadResult:
        self._ensure_configured()
        timestamp = int(time.time())
        folder = f"{settings.CLOUDINARY_FOLDER}/{subfolder}".strip("/")
        signed_params = {"timestamp": timestamp, "folder": folder}
        signature = self._signature(signed_params)
        url = f"https://api.cloudinary.com/v1_1/{settings.CLOUDINARY_CLOUD_NAME}/image/upload"

        data = {
            "api_key": settings.CLOUDINARY_API_KEY,
            "timestamp": str(timestamp),
            "folder": folder,
            "signature": signature,
        }
        files = {"file": (filename, content, content_type)}

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(url, data=data, files=files)

        if response.status_code >= 400:
            raise AppError(
                "Cloudinary upload failed.",
                status_code=status.HTTP_502_BAD_GATEWAY,
                code="cloudinary_upload_failed",
            )

        payload = response.json()
        return CloudinaryUploadResult(
            secure_url=payload["secure_url"],
            public_id=payload["public_id"],
            bytes=int(payload.get("bytes", 0)),
            format=payload.get("format"),
        )


cloudinary_service = CloudinaryService()
