from fastapi import Depends, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import AppError
from app.core.security import ACCESS_TOKEN_TYPE, decode_access_token
from app.domain.enums import UserRole
from app.entities.user import User
from app.repositories.user_repository import user_repository

settings = get_settings()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(oauth2_scheme),
) -> User:
    try:
        payload = decode_access_token(token)
    except JWTError as exc:
        raise AppError(
            "Could not validate credentials.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="invalid_credentials",
        ) from exc

    if payload.get("type") != ACCESS_TOKEN_TYPE or not payload.get("sub"):
        raise AppError(
            "Could not validate credentials.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="invalid_credentials",
        )

    user = await user_repository.get(db, int(payload["sub"]))
    if not user:
        raise AppError(
            "User not found.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="invalid_credentials",
        )
    if not user.is_active:
        raise AppError(
            "User account is disabled.",
            status_code=status.HTTP_403_FORBIDDEN,
            code="user_disabled",
        )
    return user


async def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN.value:
        raise AppError(
            "Admin role required.",
            status_code=status.HTTP_403_FORBIDDEN,
            code="admin_required",
        )
    return current_user
