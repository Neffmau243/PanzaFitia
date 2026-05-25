from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.entities.food import FoodLog
from app.repositories.base_repository import BaseRepository


class FoodLogRepository(BaseRepository[FoodLog, object, object]):
    async def get_with_user(self, db: AsyncSession, food_log_id: int) -> FoodLog | None:
        result = await db.execute(
            select(FoodLog)
            .options(selectinload(FoodLog.user), selectinload(FoodLog.components))
            .where(FoodLog.id == food_log_id)
        )
        return result.scalars().first()

    async def get_owned(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        food_log_id: int,
    ) -> FoodLog | None:
        result = await db.execute(
            select(FoodLog)
            .options(selectinload(FoodLog.components))
            .where(FoodLog.id == food_log_id, FoodLog.user_id == user_id)
        )
        return result.scalars().first()

    async def list_by_user(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        limit: int,
        offset: int,
    ) -> list[FoodLog]:
        result = await db.execute(
            select(FoodLog)
            .options(selectinload(FoodLog.components))
            .where(FoodLog.user_id == user_id)
            .order_by(FoodLog.analyzed_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_by_user(self, db: AsyncSession, *, user_id: int) -> int:
        result = await db.execute(
            select(func.count()).select_from(FoodLog).where(FoodLog.user_id == user_id)
        )
        return int(result.scalar_one() or 0)

    async def recent_by_user(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        days: int = 7,
    ) -> list[FoodLog]:
        start = datetime.now(UTC) - timedelta(days=days)
        result = await db.execute(
            select(FoodLog)
            .options(selectinload(FoodLog.components))
            .where(FoodLog.user_id == user_id, FoodLog.analyzed_at >= start)
            .order_by(FoodLog.analyzed_at.desc())
        )
        return list(result.scalars().all())

    async def summary_between(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        start: datetime,
        end: datetime,
    ) -> dict:
        result = await db.execute(
            select(
                func.coalesce(func.sum(FoodLog.calories), 0),
                func.coalesce(func.sum(FoodLog.protein_g), 0),
                func.coalesce(func.sum(FoodLog.carbs_g), 0),
                func.coalesce(func.sum(FoodLog.fat_g), 0),
                func.count(FoodLog.id),
            ).where(
                FoodLog.user_id == user_id,
                FoodLog.analyzed_at >= start,
                FoodLog.analyzed_at < end,
            )
        )
        row = result.one()
        return {
            "calories": int(row[0] or 0),
            "protein_g": float(row[1] or 0),
            "carbs_g": float(row[2] or 0),
            "fat_g": float(row[3] or 0),
            "entries": int(row[4] or 0),
        }

    async def count_between(self, db: AsyncSession, *, start: datetime, end: datetime) -> int:
        result = await db.execute(
            select(func.count()).select_from(FoodLog).where(
                FoodLog.analyzed_at >= start,
                FoodLog.analyzed_at < end,
            )
        )
        return int(result.scalar_one() or 0)

    async def top_dishes(self, db: AsyncSession, *, limit: int = 10) -> list[dict]:
        result = await db.execute(
            select(FoodLog.dish_name, func.count(FoodLog.id).label("total"))
            .group_by(FoodLog.dish_name)
            .order_by(func.count(FoodLog.id).desc())
            .limit(limit)
        )
        return [{"dish_name": row[0], "total": int(row[1])} for row in result.all()]

    async def list_admin(
        self,
        db: AsyncSession,
        *,
        limit: int,
        offset: int,
        user_id: int | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> list[FoodLog]:
        statement = select(FoodLog).options(
            selectinload(FoodLog.user),
            selectinload(FoodLog.components),
        )
        if user_id is not None:
            statement = statement.where(FoodLog.user_id == user_id)
        if start is not None:
            statement = statement.where(FoodLog.analyzed_at >= start)
        if end is not None:
            statement = statement.where(FoodLog.analyzed_at < end)
        result = await db.execute(
            statement.order_by(FoodLog.analyzed_at.desc()).limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def count_admin(
        self,
        db: AsyncSession,
        *,
        user_id: int | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> int:
        statement = select(func.count()).select_from(FoodLog)
        if user_id is not None:
            statement = statement.where(FoodLog.user_id == user_id)
        if start is not None:
            statement = statement.where(FoodLog.analyzed_at >= start)
        if end is not None:
            statement = statement.where(FoodLog.analyzed_at < end)
        result = await db.execute(statement)
        return int(result.scalar_one() or 0)


food_log_repository = FoodLogRepository(FoodLog)
