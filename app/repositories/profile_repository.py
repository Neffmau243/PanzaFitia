from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.user import UserProfile
from app.repositories.base_repository import BaseRepository


class ProfileRepository(BaseRepository[UserProfile, object, object]):
    async def get_by_user_id(self, db: AsyncSession, user_id: int) -> UserProfile | None:
        result = await db.execute(select(UserProfile).where(UserProfile.user_id == user_id))
        return result.scalars().first()


profile_repository = ProfileRepository(UserProfile)
