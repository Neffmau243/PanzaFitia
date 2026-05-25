from pydantic import EmailStr, Field

from app.dtos.common import DTO
from app.dtos.user_dto import UserDTO


class RegisterRequestDTO(DTO):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=160)


class LoginRequestDTO(DTO):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RefreshTokenRequestDTO(DTO):
    refresh_token: str = Field(min_length=20)


class LogoutRequestDTO(DTO):
    refresh_token: str = Field(min_length=20)


class TokenResponseDTO(DTO):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserDTO
