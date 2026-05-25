from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import get_password_hash
from app.domain.activity_catalog import DEFAULT_ACTIVITY_CATEGORIES
from app.domain.enums import UserRole
from app.domain.food_nutrition_catalog import NUTRITION_CATALOG, normalize_food_text
from app.entities.activity import ActivityCategory
from app.entities.nutrition import NutritionFoodItem
from app.entities.user import User, UserProfile
from app.repositories.activity_repository import activity_category_repository
from app.repositories.nutrition_repository import nutrition_food_item_repository
from app.repositories.user_repository import user_repository

settings = get_settings()


class SeedService:
    async def seed_all(self, db: AsyncSession) -> None:
        await self.seed_activity_categories(db)
        await self.seed_nutrition_catalog(db)
        await self.seed_admin(db)

    async def seed_activity_categories(self, db: AsyncSession) -> None:
        for item in DEFAULT_ACTIVITY_CATEGORIES:
            existing = await activity_category_repository.get_by_code(db, item["code"])
            if existing:
                existing.name = item["name"]
                existing.description = item["description"]
                existing.target_goal = item["target_goal"]
                existing.sort_order = item["sort_order"]
                existing.is_active = True
                continue
            db.add(ActivityCategory(**item, is_active=True))
        await db.flush()

    async def seed_nutrition_catalog(self, db: AsyncSession) -> None:
        for entry in NUTRITION_CATALOG:
            existing = await nutrition_food_item_repository.get_by_source(
                db,
                source="panza_local_seed",
                source_id=entry.category,
            )
            data = {
                "source": "panza_local_seed",
                "source_id": entry.category,
                "normalized_name": normalize_food_text(entry.display_name),
                "display_name": entry.display_name,
                "category": entry.category,
                "brand_name": None,
                "calories_per_100g": Decimal(str(entry.calories_per_100g)),
                "protein_g_per_100g": Decimal(str(entry.protein_g_per_100g)),
                "carbs_g_per_100g": Decimal(str(entry.carbs_g_per_100g)),
                "fat_g_per_100g": Decimal(str(entry.fat_g_per_100g)),
                "attribution": "Panza local seed",
                "source_url": None,
                "raw_payload": {
                    "aliases": entry.aliases,
                    "seeded": True,
                    "note": "Seeded regional fallback until INS/CENAN tables are imported.",
                },
            }
            if existing:
                for field, value in data.items():
                    setattr(existing, field, value)
                continue
            db.add(NutritionFoodItem(**data))
        await db.flush()

    async def seed_admin(self, db: AsyncSession) -> None:
        if not settings.ADMIN_SEED_EMAIL or not settings.ADMIN_SEED_PASSWORD:
            return
        existing = await user_repository.get_by_email(db, settings.ADMIN_SEED_EMAIL)
        if existing:
            return
        user = User(
            email=settings.ADMIN_SEED_EMAIL.lower(),
            password_hash=get_password_hash(settings.ADMIN_SEED_PASSWORD),
            full_name="Panza Admin",
            role=UserRole.ADMIN.value,
            is_active=True,
        )
        user.profile = UserProfile()
        db.add(user)
        await db.flush()


seed_service = SeedService()
