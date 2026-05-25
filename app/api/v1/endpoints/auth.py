from fastapi import APIRouter, Depends, status
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.core.exceptions import AppError
from app.dtos.auth_dto import (
    LoginRequestDTO,
    LogoutRequestDTO,
    RefreshTokenRequestDTO,
    RegisterRequestDTO,
    TokenResponseDTO,
)
from app.dtos.common import MessageResponse
from app.dtos.user_dto import UserDTO
from app.entities.user import User
from app.mappers.user_mapper import to_user_dto
from app.services.auth_service import auth_service

router = APIRouter()


@router.post("/register", response_model=TokenResponseDTO, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequestDTO,
    db: AsyncSession = Depends(get_db),
) -> TokenResponseDTO:
    return await auth_service.register(db, payload)


@router.post("/login", response_model=TokenResponseDTO)
async def login(
    payload: LoginRequestDTO,
    db: AsyncSession = Depends(get_db),
) -> TokenResponseDTO:
    return await auth_service.login(db, payload)


@router.post("/refresh", response_model=TokenResponseDTO)
async def refresh(
    payload: RefreshTokenRequestDTO,
    db: AsyncSession = Depends(get_db),
) -> TokenResponseDTO:
    try:
        return await auth_service.refresh(db, payload.refresh_token)
    except JWTError as exc:
        raise AppError(
            "Invalid refresh token.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            code="invalid_refresh_token",
        ) from exc


@router.post("/logout", response_model=MessageResponse)
async def logout(payload: LogoutRequestDTO) -> MessageResponse:
    try:
        await auth_service.logout(payload.refresh_token)
    except JWTError:
        pass
    return MessageResponse(message="Logged out.")


@router.get("/me", response_model=UserDTO)
async def me(current_user: User = Depends(get_current_user)) -> UserDTO:
    return to_user_dto(current_user)
