from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.entities.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User, object, object]):
    async def get_with_profile(self, db: AsyncSession, user_id: int) -> User | None:
        result = await db.execute(
            select(User).options(selectinload(User.profile)).where(User.id == user_id)
        )
        return result.scalars().first()

    async def get_by_email(self, db: AsyncSession, email: str) -> User | None:
        result = await db.execute(
            select(User).options(selectinload(User.profile)).where(User.email == email.lower())
        )
        return result.scalars().first()

    async def list_users(
        self,
        db: AsyncSession,
        *,
        limit: int,
        offset: int,
    ) -> list[User]:
        result = await db.execute(
            select(User)
            .options(selectinload(User.profile))
            .order_by(User.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())

    async def count_total(self, db: AsyncSession) -> int:
        result = await db.execute(select(func.count()).select_from(User))
        return int(result.scalar_one() or 0)

    async def count_active(self, db: AsyncSession) -> int:
        result = await db.execute(
            select(func.count()).select_from(User).where(User.is_active.is_(True))
        )
        return int(result.scalar_one() or 0)

    async def registrations_by_day(self, db: AsyncSession, *, days: int = 14) -> list[dict]:
        start = datetime.now(UTC) - timedelta(days=days)
        result = await db.execute(
            select(func.date(User.created_at), func.count(User.id))
            .where(User.created_at >= start)
            .group_by(func.date(User.created_at))
            .order_by(func.date(User.created_at))
        )
        return [{"date": str(row[0]), "total": int(row[1])} for row in result.all()]


user_repository = UserRepository(User)
