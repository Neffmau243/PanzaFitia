from datetime import datetime

from pydantic import Field

from app.dtos.common import DTO, PaginationMeta


class ActivityCategoryDTO(DTO):
    id: int
    code: str
    name: str
    description: str | None = None
    target_goal: str | None = None
    sort_order: int


class RecommendationItemDTO(DTO):
    activity_name: str = Field(min_length=1, max_length=160)
    category: str | None = None
    duration_minutes: int = Field(ge=5, le=240)
    intensity: str | None = Field(default=None, max_length=40)
    reason: str = Field(min_length=1, max_length=1000)


class ActivityRecommendationDTO(DTO):
    id: int
    activity_name: str
    duration_minutes: int
    intensity: str | None = None
    reason: str
    source: str
    category: ActivityCategoryDTO | None = None
    created_at: datetime


class RecommendationResponseDTO(DTO):
    generated_for_date: str
    source: str
    items: list[RecommendationItemDTO]


class RecommendationHistoryResponseDTO(DTO):
    items: list[ActivityRecommendationDTO]
    pagination: PaginationMeta
