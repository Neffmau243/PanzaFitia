from datetime import datetime

from pydantic import Field

from app.dtos.common import DTO, PaginationMeta


class HydrationLogDTO(DTO):
    id: int
    amount_ml: int
    logged_at: datetime
    note: str | None = None
    created_at: datetime


class HydrationLogCreateDTO(DTO):
    amount_ml: int = Field(ge=1, le=5000)
    logged_at: datetime | None = None
    note: str | None = Field(default=None, max_length=160)


class HydrationLogUpdateDTO(DTO):
    amount_ml: int | None = Field(default=None, ge=1, le=5000)
    logged_at: datetime | None = None
    note: str | None = Field(default=None, max_length=160)


class HydrationHistoryResponseDTO(DTO):
    items: list[HydrationLogDTO]
    pagination: PaginationMeta


class HydrationSummaryDTO(DTO):
    date: str
    consumed_ml: int
    goal_ml: int | None = None
    remaining_ml: int | None = None
    progress_pct: float | None = None
    entries: int
    goals_ready: bool = False
    missing_profile_fields: list[str] = Field(default_factory=list)
    goals_message: str | None = None
