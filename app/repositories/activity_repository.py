from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.entities.activity import ActivityCategory, ActivityRecommendation
from app.repositories.base_repository import BaseRepository


class ActivityCategoryRepository(BaseRepository[ActivityCategory, object, object]):
    async def get_by_code(self, db: AsyncSession, code: str) -> ActivityCategory | None:
        result = await db.execute(select(ActivityCategory).where(ActivityCategory.code == code))
        return result.scalars().first()

    async def list_active(self, db: AsyncSession) -> list[ActivityCategory]:
        result = await db.execute(
            select(ActivityCategory)
            .where(ActivityCategory.is_active.is_(True))
            .order_by(ActivityCategory.sort_order, ActivityCategory.name)
        )
        return list(result.scalars().all())


class ActivityRecommendationRepository(BaseRepository[ActivityRecommendation, object, object]):
    async def list_by_user_between(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        start: datetime,
        end: datetime,
    ) -> list[ActivityRecommendation]:
        result = await db.execute(
            select(ActivityRecommendation)
            .options(selectinload(ActivityRecommendation.category))
            .where(
                ActivityRecommendation.user_id == user_id,
                ActivityRecommendation.created_at >= start,
                ActivityRecommendation.created_at < end,
            )
            .order_by(ActivityRecommendation.created_at.desc())
        )
        return list(result.scalars().all())

    async def list_by_user(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        limit: int,
        offset: int,
    ) -> list[ActivityRecommendation]:
        result = await db.execute(
            select(ActivityRecommendation)
            .options(selectinload(ActivityRecommendation.category))
            .where(ActivityRecommendation.user_id == user_id)
            .order_by(ActivityRecommendation.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_by_user(self, db: AsyncSession, *, user_id: int) -> int:
        result = await db.execute(
            select(func.count())
            .select_from(ActivityRecommendation)
            .where(ActivityRecommendation.user_id == user_id)
        )
        return int(result.scalar_one() or 0)


activity_category_repository = ActivityCategoryRepository(ActivityCategory)
activity_recommendation_repository = ActivityRecommendationRepository(ActivityRecommendation)
