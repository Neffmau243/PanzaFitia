from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.security import (
    REFRESH_TOKEN_TYPE,
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    get_password_hash,
    verify_password,
)
from app.domain.enums import Goal, UserRole
from app.dtos.auth_dto import LoginRequestDTO, RegisterRequestDTO, TokenResponseDTO
from app.entities.user import User, UserProfile
from app.mappers.user_mapper import to_user_dto
from app.repositories.user_repository import user_repository

settings = get_settings()


class AuthService:
    async def register(self, db: AsyncSession, payload: RegisterRequestDTO) -> TokenResponseDTO:
        existing = await user_repository.get_by_email(db, payload.email)
        if existing:
            raise AppError(
                "Email already registered.",
                status_code=status.HTTP_409_CONFLICT,
                code="email_already_registered",
            )

        user = User(
            email=payload.email.lower(),
            password_hash=get_password_hash(payload.password),
            full_name=payload.full_name,
            role=UserRole.USER.value,
            is_active=True,
        )
        user.profile = UserProfile(goal=Goal.MAINTAIN.value)
        db.add(user)
        await db.flush()
        await db.refresh(user, attribute_names=["profile"])
        return await self._issue_tokens(user)

    async def login(self, db: AsyncSession, payload: LoginRequestDTO) -> TokenResponseDTO:
        user = await user_repository.get_by_email(db, payload.email)
        if not user or not verify_password(payload.password, user.password_hash):
            raise AppError(
                "Invalid email or password.",
                status_code=status.HTTP_401_UNAUTHORIZED,
                code="invalid_credentials",
            )
        if not user.is_active:
            raise AppError(
                "User account is disabled.",
                status_code=status.HTTP_403_FORBIDDEN,
                code="user_disabled",
            )
        return await self._issue_tokens(user)

    async def refresh(self, db: AsyncSession, refresh_token: str) -> TokenResponseDTO:
        payload = decode_refresh_token(refresh_token)
        if payload.get("type") != REFRESH_TOKEN_TYPE:
            raise AppError(
                "Invalid refresh token.",
                status_code=status.HTTP_401_UNAUTHORIZED,
                code="invalid_refresh_token",
            )

        user_id = int(payload["sub"])

        user = await user_repository.get(db, user_id)
        if not user or not user.is_active:
            raise AppError(
                "User account is disabled.",
                status_code=status.HTTP_403_FORBIDDEN,
                code="user_disabled",
            )
        return await self._issue_tokens(user)

    async def logout(self, refresh_token: str) -> None:
        decode_refresh_token(refresh_token)

    async def _issue_tokens(self, user: User) -> TokenResponseDTO:
        access_token, _, _ = create_access_token(subject=user.id, role=user.role)
        refresh_token, _, _ = create_refresh_token(
            subject=user.id,
            role=user.role,
        )
        return TokenResponseDTO(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=to_user_dto(user),
        )


auth_service = AuthService()
