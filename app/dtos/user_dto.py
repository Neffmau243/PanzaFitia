from datetime import datetime

from pydantic import EmailStr, Field

from app.domain.enums import ActivityLevel, Goal, Sex, UserRole
from app.dtos.common import DTO


class UserDTO(DTO):
    id: int
    email: EmailStr
    full_name: str | None = None
    role: UserRole
    is_active: bool
    created_at: datetime


class UserProfileDTO(DTO):
    id: int | None = None
    user_id: int
    height_cm: float | None = None
    weight_kg: float | None = None
    age: int | None = None
    sex: Sex | None = None
    goal: Goal
    activity_level: ActivityLevel | None = None
    body_fat_percentage: float | None = None
    bmr: float | None = None
    tdee: float | None = None
    daily_calorie_goal: int | None = None
    daily_protein_goal_g: float | None = None
    daily_carbs_goal_g: float | None = None
    daily_fat_goal_g: float | None = None
    daily_water_goal_ml: int | None = None
    onboarding_completed: bool = False
    missing_onboarding_fields: list[str] = []
    profile_photo_url: str | None = None
    body_photo_url: str | None = None
    updated_at: datetime | None = None


class UserProfileUpdateDTO(DTO):
    height_cm: float | None = Field(default=None, ge=80, le=260)
    weight_kg: float | None = Field(default=None, ge=25, le=400)
    age: int | None = Field(default=None, ge=13, le=120)
    sex: Sex | None = None
    goal: Goal | None = None
    activity_level: ActivityLevel | None = None
    profile_photo_url: str | None = Field(default=None, max_length=500)


class BodyFatAnalysisDTO(DTO):
    body_fat_percentage: float = Field(ge=1, le=80)
    confidence_level: str
    visual_notes: str | None = None
    safety_note: str | None = None
    body_photo_url: str
    profile: UserProfileDTO
