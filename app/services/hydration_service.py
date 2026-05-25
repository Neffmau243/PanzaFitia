from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.dtos.common import MessageResponse, PaginationMeta
from app.dtos.hydration_dto import (
    HydrationHistoryResponseDTO,
    HydrationLogCreateDTO,
    HydrationLogDTO,
    HydrationLogUpdateDTO,
    HydrationSummaryDTO,
)
from app.entities.hydration import HydrationLog
from app.entities.user import User
from app.mappers.hydration_mapper import to_hydration_log_dto
from app.repositories.hydration_repository import hydration_log_repository
from app.repositories.profile_repository import profile_repository


class HydrationService:
    async def create_log(
        self,
        db: AsyncSession,
        user: User,
        payload: HydrationLogCreateDTO,
    ) -> HydrationLogDTO:
        hydration_log = HydrationLog(
            user_id=user.id,
            amount_ml=payload.amount_ml,
            logged_at=payload.logged_at or datetime.now(UTC),
            note=payload.note,
        )
        db.add(hydration_log)
        await db.flush()
        await db.refresh(hydration_log)
        return to_hydration_log_dto(hydration_log)

    async def history(
        self,
        db: AsyncSession,
        user: User,
        *,
        limit: int,
        offset: int,
    ) -> HydrationHistoryResponseDTO:
        items = await hydration_log_repository.list_by_user(
            db,
            user_id=user.id,
            limit=limit,
            offset=offset,
        )
        total = await hydration_log_repository.count_by_user(db, user_id=user.id)
        return HydrationHistoryResponseDTO(
            items=[to_hydration_log_dto(item) for item in items],
            pagination=PaginationMeta(limit=limit, offset=offset, total=total),
        )

    async def today_summary(self, db: AsyncSession, user: User) -> HydrationSummaryDTO:
        now = datetime.now(UTC)
        start = datetime(now.year, now.month, now.day, tzinfo=UTC)
        end = start + timedelta(days=1)
        summary = await hydration_log_repository.summary_between(
            db,
            user_id=user.id,
            start=start,
            end=end,
        )
        profile = await profile_repository.get_by_user_id(db, user.id)
        goal_ml = profile.daily_water_goal_ml if profile else None
        missing_fields = self._missing_hydration_goal_fields(profile)
        goals_ready = bool(goal_ml and not missing_fields)
        return HydrationSummaryDTO(
            date=start.date().isoformat(),
            consumed_ml=summary["consumed_ml"],
            goal_ml=goal_ml,
            remaining_ml=self._remaining_ml(summary["consumed_ml"], goal_ml),
            progress_pct=self._pct(summary["consumed_ml"], goal_ml),
            entries=summary["entries"],
            goals_ready=goals_ready,
            missing_profile_fields=missing_fields,
            goals_message=self._goals_message(goals_ready, missing_fields),
        )

    async def update_log(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
        payload: HydrationLogUpdateDTO,
    ) -> HydrationLogDTO:
        hydration_log = await hydration_log_repository.get_owned(
            db,
            user_id=user.id,
            hydration_log_id=log_id,
        )
        if not hydration_log:
            raise AppError(
                "Hydration log not found.",
                status_code=404,
                code="hydration_log_not_found",
            )

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(hydration_log, field, value)

        await db.flush()
        await db.refresh(hydration_log)
        return to_hydration_log_dto(hydration_log)

    async def delete_log(
        self,
        db: AsyncSession,
        user: User,
        *,
        log_id: int,
    ) -> MessageResponse:
        hydration_log = await hydration_log_repository.get_owned(
            db,
            user_id=user.id,
            hydration_log_id=log_id,
        )
        if not hydration_log:
            raise AppError(
                "Hydration log not found.",
                status_code=404,
                code="hydration_log_not_found",
            )
        await db.delete(hydration_log)
        await db.flush()
        return MessageResponse(message="Hydration log deleted.")

    def _missing_hydration_goal_fields(self, profile) -> list[str]:
        if profile is None:
            return ["profile"]
        if profile.weight_kg in (None, ""):
            return ["weight_kg"]
        return []

    def _remaining_ml(self, consumed_ml: int, goal_ml: int | None) -> int | None:
        if goal_ml is None:
            return None
        return max(goal_ml - consumed_ml, 0)

    def _pct(self, consumed_ml: int, goal_ml: int | None) -> float | None:
        if not goal_ml:
            return None
        return round((consumed_ml / goal_ml) * 100, 2)

    def _goals_message(self, goals_ready: bool, missing_fields: list[str]) -> str:
        if goals_ready:
            return "Daily hydration goal is ready."
        if missing_fields == ["profile"]:
            return "Create your profile to calculate a daily hydration goal."
        return "Add your weight to calculate a daily hydration goal."


hydration_service = HydrationService()
