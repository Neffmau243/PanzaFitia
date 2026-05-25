from sqlalchemy import desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.food import FoodAnalysisFeedback
from app.repositories.base_repository import BaseRepository


class FoodAnalysisFeedbackRepository(BaseRepository[FoodAnalysisFeedback, object, object]):
    async def learning_hints(
        self,
        db: AsyncSession,
        *,
        terms: list[str],
        limit: int = 6,
    ) -> list[FoodAnalysisFeedback]:
        normalized_terms = [term for term in terms if len(term) >= 4][:8]
        statement = (
            select(FoodAnalysisFeedback)
            .where(FoodAnalysisFeedback.status.in_(("applied", "stored")))
            .order_by(desc(FoodAnalysisFeedback.created_at))
            .limit(limit)
        )

        if normalized_terms:
            statement = statement.where(
                or_(
                    *[
                        FoodAnalysisFeedback.learning_terms.like(f"%{term}%")
                        for term in normalized_terms
                    ]
                )
            )

        result = await db.execute(statement)
        return list(result.scalars().all())


food_analysis_feedback_repository = FoodAnalysisFeedbackRepository(FoodAnalysisFeedback)
