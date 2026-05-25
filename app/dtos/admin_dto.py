from datetime import datetime

from pydantic import EmailStr, Field

from app.domain.enums import ActivityLevel, ConfidenceLevel, Goal, Sex, UserRole
from app.dtos.common import DTO, PaginationMeta
from app.dtos.food_dto import FoodLogDTO
from app.dtos.user_dto import UserDTO, UserProfileDTO


class TopDishDTO(DTO):
    dish_name: str
    total: int


class DailyRegistrationDTO(DTO):
    date: str
    total: int


class AdminStatsDTO(DTO):
    total_users: int
    active_users: int
    food_analyses_today: int
    food_analyses_this_week: int
    food_analyses_this_month: int
    top_dishes: list[TopDishDTO]
    registrations_by_day: list[DailyRegistrationDTO]


class AdminUserDTO(DTO):
    user: UserDTO
    profile: UserProfileDTO | None = None


class AdminUserCreateDTO(DTO):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=160)
    role: UserRole = UserRole.USER
    is_active: bool = True


class AdminUserUpdateDTO(DTO):
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=160)
    role: UserRole | None = None
    is_active: bool | None = None


class AdminUserProfileUpdateDTO(DTO):
    height_cm: float | None = Field(default=None, ge=80, le=260)
    weight_kg: float | None = Field(default=None, ge=25, le=400)
    age: int | None = Field(default=None, ge=13, le=120)
    sex: Sex | None = None
    goal: Goal | None = None
    activity_level: ActivityLevel | None = None
    body_fat_percentage: float | None = Field(default=None, ge=1, le=80)
    profile_photo_url: str | None = Field(default=None, max_length=500)
    body_photo_url: str | None = Field(default=None, max_length=500)


class AdminUsersResponseDTO(DTO):
    items: list[AdminUserDTO]
    pagination: PaginationMeta


class AdminFoodLogDTO(FoodLogDTO):
    user_id: int
    user_email: str | None = None
    created_at: datetime


class AdminFoodLogsResponseDTO(DTO):
    items: list[AdminFoodLogDTO]
    pagination: PaginationMeta


class AdminFoodLogUpdateDTO(DTO):
    dish_name: str | None = Field(default=None, min_length=1, max_length=180)
    calories: int | None = Field(default=None, ge=0, le=5000)
    protein_g: float | None = Field(default=None, ge=0, le=500)
    carbs_g: float | None = Field(default=None, ge=0, le=800)
    fat_g: float | None = Field(default=None, ge=0, le=500)
    confidence_level: ConfidenceLevel | None = None
