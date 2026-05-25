from datetime import UTC, datetime, timedelta
from decimal import Decimal

from fastapi import status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.core.security import get_password_hash
from app.domain.enums import Goal, UserRole
from app.dtos.admin_dto import (
    AdminFoodLogDTO,
    AdminFoodLogsResponseDTO,
    AdminFoodLogUpdateDTO,
    AdminStatsDTO,
    AdminUserCreateDTO,
    AdminUserDTO,
    AdminUserProfileUpdateDTO,
    AdminUsersResponseDTO,
    AdminUserUpdateDTO,
    DailyRegistrationDTO,
    TopDishDTO,
)
from app.dtos.common import PaginationMeta
from app.entities.user import User, UserProfile
from app.mappers.food_mapper import to_admin_food_log_dto
from app.mappers.user_mapper import to_admin_user_dto
from app.repositories.food_log_repository import food_log_repository
from app.repositories.user_repository import user_repository
from app.services.profile_service import profile_service


class AdminService:
    async def stats(self, db: AsyncSession) -> AdminStatsDTO:
        now = datetime.now(UTC)
        today_start = datetime(now.year, now.month, now.day, tzinfo=UTC)
        week_start = today_start - timedelta(days=today_start.weekday())
        month_start = datetime(now.year, now.month, 1, tzinfo=UTC)
        tomorrow = today_start + timedelta(days=1)

        total_users = await user_repository.count_total(db)
        active_users = await user_repository.count_active(db)
        food_today = await food_log_repository.count_between(
            db,
            start=today_start,
            end=tomorrow,
        )
        food_week = await food_log_repository.count_between(db, start=week_start, end=tomorrow)
        food_month = await food_log_repository.count_between(db, start=month_start, end=tomorrow)
        top_dishes = await food_log_repository.top_dishes(db, limit=10)
        registrations = await user_repository.registrations_by_day(db, days=14)

        return AdminStatsDTO(
            total_users=total_users,
            active_users=active_users,
            food_analyses_today=food_today,
            food_analyses_this_week=food_week,
            food_analyses_this_month=food_month,
            top_dishes=[TopDishDTO(**item) for item in top_dishes],
            registrations_by_day=[DailyRegistrationDTO(**item) for item in registrations],
        )

    async def users(
        self,
        db: AsyncSession,
        *,
        limit: int,
        offset: int,
    ) -> AdminUsersResponseDTO:
        users = await user_repository.list_users(db, limit=limit, offset=offset)
        total = await user_repository.count_total(db)
        return AdminUsersResponseDTO(
            items=[to_admin_user_dto(user) for user in users],
            pagination=PaginationMeta(limit=limit, offset=offset, total=total),
        )

    async def create_user(self, db: AsyncSession, payload: AdminUserCreateDTO) -> AdminUserDTO:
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
            role=payload.role or UserRole.USER.value,
            is_active=payload.is_active,
        )
        user.profile = UserProfile(goal=Goal.MAINTAIN.value)
        db.add(user)
        await db.flush()
        created = await user_repository.get_with_profile(db, user.id)
        return to_admin_user_dto(created)

    async def user_detail(self, db: AsyncSession, *, user_id: int) -> AdminUserDTO:
        user = await self._get_user_with_profile_or_404(db, user_id)
        return to_admin_user_dto(user)

    async def update_user(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        payload: AdminUserUpdateDTO,
    ) -> AdminUserDTO:
        user = await self._get_user_with_profile_or_404(db, user_id)
        update_data = payload.model_dump(exclude_unset=True)

        new_email = update_data.pop("email", None)
        if new_email is not None and new_email.lower() != user.email:
            existing = await user_repository.get_by_email(db, new_email)
            if existing and existing.id != user.id:
                raise AppError(
                    "Email already registered.",
                    status_code=status.HTTP_409_CONFLICT,
                    code="email_already_registered",
                )
            user.email = new_email.lower()

        password = update_data.pop("password", None)
        if password:
            user.password_hash = get_password_hash(password)

        for field, value in update_data.items():
            setattr(user, field, value)

        await db.flush()
        updated = await user_repository.get_with_profile(db, user.id)
        return to_admin_user_dto(updated)

    async def update_user_profile(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        payload: AdminUserProfileUpdateDTO,
    ) -> AdminUserDTO:
        user = await self._get_user_with_profile_or_404(db, user_id)
        profile = user.profile
        if profile is None:
            profile = UserProfile(user_id=user.id, goal=Goal.MAINTAIN.value)
            db.add(profile)
            await db.flush()

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(profile, field, value)

        profile_service.apply_profile_calculations(profile)
        await db.flush()
        updated = await user_repository.get_with_profile(db, user.id)
        return to_admin_user_dto(updated)

    async def toggle_user_active(self, db: AsyncSession, *, user_id: int) -> dict:
        user = await user_repository.get(db, user_id)
        if not user:
            raise AppError(
                "User not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                code="user_not_found",
            )
        user.is_active = not user.is_active
        await db.flush()
        await db.refresh(user)
        return {"user_id": user.id, "is_active": user.is_active}

    async def food_logs(
        self,
        db: AsyncSession,
        *,
        limit: int,
        offset: int,
        user_id: int | None,
        start: datetime | None,
        end: datetime | None,
    ) -> AdminFoodLogsResponseDTO:
        logs = await food_log_repository.list_admin(
            db,
            limit=limit,
            offset=offset,
            user_id=user_id,
            start=start,
            end=end,
        )
        total = await food_log_repository.count_admin(
            db,
            user_id=user_id,
            start=start,
            end=end,
        )
        return AdminFoodLogsResponseDTO(
            items=[to_admin_food_log_dto(log) for log in logs],
            pagination=PaginationMeta(limit=limit, offset=offset, total=total),
        )

    async def update_food_log(
        self,
        db: AsyncSession,
        *,
        log_id: int,
        payload: AdminFoodLogUpdateDTO,
    ) -> AdminFoodLogDTO:
        food_log = await food_log_repository.get_with_user(db, log_id)
        if not food_log:
            raise AppError(
                "Food log not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                code="food_log_not_found",
            )

        previous_values = {
            "dish_name": food_log.dish_name,
            "calories": food_log.calories,
            "protein_g": float(food_log.protein_g),
            "carbs_g": float(food_log.carbs_g),
            "fat_g": float(food_log.fat_g),
            "confidence_level": food_log.confidence_level,
        }
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field in {"protein_g", "carbs_g", "fat_g"} and value is not None:
                value = Decimal(str(value))
            setattr(food_log, field, value)

        raw_ai_response = dict(food_log.raw_ai_response or {})
        raw_ai_response["admin_correction"] = {
            "corrected_at": datetime.now(UTC).isoformat(),
            "previous_values": previous_values,
            "new_values": payload.model_dump(exclude_unset=True),
        }
        food_log.raw_ai_response = raw_ai_response

        await db.flush()
        updated = await food_log_repository.get_with_user(db, log_id)
        return to_admin_food_log_dto(updated)

    async def _get_user_with_profile_or_404(self, db: AsyncSession, user_id: int) -> User:
        user = await user_repository.get_with_profile(db, user_id)
        if not user:
            raise AppError(
                "User not found.",
                status_code=status.HTTP_404_NOT_FOUND,
                code="user_not_found",
            )
        return user


admin_service = AdminService()
