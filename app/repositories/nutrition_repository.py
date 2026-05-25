from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.nutrition import NutritionFoodItem
from app.repositories.base_repository import BaseRepository


class NutritionFoodItemRepository(BaseRepository[NutritionFoodItem, object, object]):
    async def get_by_source(
        self,
        db: AsyncSession,
        *,
        source: str,
        source_id: str,
    ) -> NutritionFoodItem | None:
        result = await db.execute(
            select(NutritionFoodItem).where(
                NutritionFoodItem.source == source,
                NutritionFoodItem.source_id == source_id,
            )
        )
        return result.scalars().first()

    async def find_by_name(
        self,
        db: AsyncSession,
        *,
        normalized_name: str,
        category: str | None = None,
        limit: int = 5,
    ) -> list[NutritionFoodItem]:
        statement = select(NutritionFoodItem).where(
            NutritionFoodItem.normalized_name.like(f"%{normalized_name}%")
        )
        if category:
            statement = statement.where(NutritionFoodItem.category == category)
        result = await db.execute(statement.order_by(NutritionFoodItem.source).limit(limit))
        return list(result.scalars().all())

    async def find_by_category(
        self,
        db: AsyncSession,
        *,
        category: str,
        limit: int = 5,
    ) -> list[NutritionFoodItem]:
        result = await db.execute(
            select(NutritionFoodItem)
            .where(NutritionFoodItem.category == category)
            .order_by(NutritionFoodItem.source)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def upsert_from_candidate(self, db: AsyncSession, candidate) -> NutritionFoodItem:
        existing = await self.get_by_source(
            db,
            source=candidate.source,
            source_id=candidate.source_id,
        )
        data = {
            "source": candidate.source,
            "source_id": candidate.source_id,
            "normalized_name": candidate.normalized_name,
            "display_name": candidate.display_name,
            "category": candidate.category,
            "brand_name": candidate.brand_name,
            "calories_per_100g": Decimal(str(candidate.calories_per_100g)),
            "protein_g_per_100g": Decimal(str(candidate.protein_g_per_100g)),
            "carbs_g_per_100g": Decimal(str(candidate.carbs_g_per_100g)),
            "fat_g_per_100g": Decimal(str(candidate.fat_g_per_100g)),
            "attribution": candidate.attribution,
            "source_url": candidate.source_url,
            "raw_payload": candidate.raw_payload,
            "last_synced_at": datetime.now(UTC),
        }
        if existing:
            for field, value in data.items():
                setattr(existing, field, value)
            await db.flush()
            await db.refresh(existing)
            return existing

        item = NutritionFoodItem(**data)
        db.add(item)
        await db.flush()
        await db.refresh(item)
        return item


nutrition_food_item_repository = NutritionFoodItemRepository(NutritionFoodItem)
