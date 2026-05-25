from fastapi import UploadFile, status

from app.core.config import get_settings
from app.core.exceptions import AppError

settings = get_settings()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


async def read_valid_image(file: UploadFile) -> tuple[bytes, str]:
    content_type = file.content_type or ""
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise AppError(
            "Only jpeg, png, or webp images are supported.",
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            code="unsupported_image_type",
        )

    content = await file.read()
    if not content:
        raise AppError(
            "Image is empty.",
            status_code=status.HTTP_400_BAD_REQUEST,
            code="empty_image",
        )
    if len(content) > settings.max_image_bytes:
        raise AppError(
            f"Image is too large. Max size is {settings.MAX_IMAGE_SIZE_MB} MB.",
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            code="image_too_large",
        )
    return content, content_type
