from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.hydration import HydrationLog
from app.repositories.base_repository import BaseRepository


class HydrationLogRepository(BaseRepository[HydrationLog, object, object]):
    async def get_owned(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        hydration_log_id: int,
    ) -> HydrationLog | None:
        result = await db.execute(
            select(HydrationLog).where(
                HydrationLog.id == hydration_log_id,
                HydrationLog.user_id == user_id,
            )
        )
        return result.scalars().first()

    async def list_by_user(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        limit: int,
        offset: int,
    ) -> list[HydrationLog]:
        result = await db.execute(
            select(HydrationLog)
            .where(HydrationLog.user_id == user_id)
            .order_by(HydrationLog.logged_at.desc(), HydrationLog.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_by_user(self, db: AsyncSession, *, user_id: int) -> int:
        result = await db.execute(
            select(func.count()).select_from(HydrationLog).where(HydrationLog.user_id == user_id)
        )
        return int(result.scalar_one() or 0)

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
                func.coalesce(func.sum(HydrationLog.amount_ml), 0),
                func.count(HydrationLog.id),
            ).where(
                HydrationLog.user_id == user_id,
                HydrationLog.logged_at >= start,
                HydrationLog.logged_at < end,
            )
        )
        row = result.one()
        return {
            "consumed_ml": int(row[0] or 0),
            "entries": int(row[1] or 0),
        }


hydration_log_repository = HydrationLogRepository(HydrationLog)
