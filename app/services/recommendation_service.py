from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.enums import Goal, RecommendationSource
from app.dtos.common import PaginationMeta
from app.dtos.recommendation_dto import (
    ActivityCategoryDTO,
    RecommendationHistoryResponseDTO,
    RecommendationItemDTO,
    RecommendationResponseDTO,
)
from app.entities.activity import ActivityRecommendation
from app.entities.user import User, UserProfile
from app.mappers.recommendation_mapper import to_category_dto, to_recommendation_dto
from app.repositories.activity_repository import (
    activity_category_repository,
    activity_recommendation_repository,
)
from app.repositories.food_log_repository import food_log_repository
from app.repositories.profile_repository import profile_repository
from app.services.external.groq_service import groq_service

SPANISH_RECOMMENDATION_TEXT = {
    "Full-body strength session": "Fuerza de cuerpo completo",
    "Incline walk": "Caminata inclinada suave",
    "Mobility reset": "Movilidad y respiracion",
    "Brisk walk intervals": "Caminata rapida por intervalos",
    "Basic strength circuit": "Circuito basico de fuerza",
    "Recovery walk": "Caminata de recuperacion",
    "Mixed cardio session": "Cardio mixto",
    "Strength basics": "Fuerza basica",
    "Stretch and mobility": "Estiramiento y movilidad",
    "Your goal prioritizes muscle gain and progressive resistance.": (
        "Tu objetivo prioriza ganar masa muscular y progresar en resistencia."
    ),
    "Light cardio supports recovery without stealing focus from strength.": (
        "El cardio suave apoya la recuperacion sin quitarle foco a la fuerza."
    ),
    "Mobility work helps you keep consistency and movement quality.": (
        "La movilidad ayuda a sostener la constancia y la calidad del movimiento."
    ),
    "Low-impact cardio helps increase daily energy expenditure.": (
        "El cardio de bajo impacto ayuda a elevar el gasto energetico diario."
    ),
    "Strength work helps preserve muscle while losing fat.": (
        "La fuerza ayuda a preservar musculo mientras pierdes grasa."
    ),
    "A short session keeps momentum without adding much fatigue.": (
        "Una sesion corta mantiene el ritmo sin sumar demasiada fatiga."
    ),
    "Balanced conditioning fits a maintenance goal.": (
        "Un acondicionamiento equilibrado encaja con una meta de mantenimiento."
    ),
    "Resistance work keeps strength and lean mass stable.": (
        "El trabajo de resistencia mantiene la fuerza y la masa magra estables."
    ),
    "Mobility keeps the plan sustainable.": (
        "La movilidad hace que el plan sea mas sostenible."
    ),
}


class RecommendationService:
    async def list_categories(self, db: AsyncSession) -> list[ActivityCategoryDTO]:
        categories = await activity_category_repository.list_active(db)
        return [to_category_dto(category) for category in categories]

    async def daily_recommendations(
        self,
        db: AsyncSession,
        user: User,
        *,
        force: bool = False,
    ) -> RecommendationResponseDTO:
        today_start = self._start_of_today()
        tomorrow_start = today_start + timedelta(days=1)
        if not force:
            existing = await activity_recommendation_repository.list_by_user_between(
                db,
                user_id=user.id,
                start=today_start,
                end=tomorrow_start,
            )
            if existing:
                return RecommendationResponseDTO(
                    generated_for_date=today_start.date().isoformat(),
                    source=existing[0].source,
                    items=[self._item_from_entity(item) for item in existing[:3]],
                )

        profile = await profile_repository.get_by_user_id(db, user.id)
        categories = await activity_category_repository.list_active(db)
        recent_logs = await food_log_repository.recent_by_user(db, user_id=user.id, days=7)
        context = self._build_context(profile, categories, recent_logs)

        try:
            ai_payload = await groq_service.generate_recommendations(context)
            items = [
                self._normalize_recommendation_item(
                    RecommendationItemDTO(
                        activity_name=item.get("activity_name", "Caminata ligera"),
                        category=item.get("category"),
                        duration_minutes=int(item.get("duration_minutes", 30)),
                        intensity=item.get("intensity", "moderate"),
                        reason=item.get(
                            "reason",
                            "Recomendacion ajustada a tu objetivo y actividad reciente.",
                        ),
                    )
                )
                for item in ai_payload.get("recommendations", [])[:3]
            ]
            source = RecommendationSource.AI.value
        except Exception:
            items = self._rule_based_recommendations(profile)
            source = RecommendationSource.RULES.value

        response = RecommendationResponseDTO(
            generated_for_date=datetime.now(UTC).date().isoformat(),
            source=source,
            items=items,
        )
        await self._persist_recommendations(db, user.id, items, categories, source)
        return response

    async def history(
        self,
        db: AsyncSession,
        user: User,
        *,
        limit: int,
        offset: int,
    ) -> RecommendationHistoryResponseDTO:
        items = await activity_recommendation_repository.list_by_user(
            db,
            user_id=user.id,
            limit=limit,
            offset=offset,
        )
        total = await activity_recommendation_repository.count_by_user(db, user_id=user.id)
        return RecommendationHistoryResponseDTO(
            items=[to_recommendation_dto(item) for item in items],
            pagination=PaginationMeta(limit=limit, offset=offset, total=total),
        )

    def _start_of_today(self) -> datetime:
        now = datetime.now(UTC)
        return datetime(now.year, now.month, now.day, tzinfo=UTC)

    def _build_context(
        self,
        profile: UserProfile | None,
        categories: list,
        food_logs: list,
    ) -> dict:
        return {
            "profile": {
                "height_cm": profile.height_cm if profile else None,
                "weight_kg": profile.weight_kg if profile else None,
                "age": profile.age if profile else None,
                "sex": profile.sex if profile else None,
                "goal": profile.goal if profile else Goal.MAINTAIN.value,
                "activity_level": profile.activity_level if profile else None,
                "body_fat_percentage": profile.body_fat_percentage if profile else None,
                "bmr": profile.bmr if profile else None,
                "tdee": profile.tdee if profile else None,
                "daily_calorie_goal": profile.daily_calorie_goal if profile else None,
                "daily_protein_goal_g": profile.daily_protein_goal_g if profile else None,
                "daily_carbs_goal_g": profile.daily_carbs_goal_g if profile else None,
                "daily_fat_goal_g": profile.daily_fat_goal_g if profile else None,
            },
            "categories": [
                {
                    "code": category.code,
                    "name": category.name,
                    "target_goal": category.target_goal,
                }
                for category in categories
            ],
            "last_7_days_food": [
                {
                    "dish_name": log.dish_name,
                    "calories": log.calories,
                    "protein_g": log.protein_g,
                    "carbs_g": log.carbs_g,
                    "fat_g": log.fat_g,
                    "analyzed_at": log.analyzed_at,
                }
                for log in food_logs
            ],
        }

    async def _persist_recommendations(
        self,
        db: AsyncSession,
        user_id: int,
        items: list[RecommendationItemDTO],
        categories: list,
        source: str,
    ) -> None:
        categories_by_key = {
            key.lower(): category
            for category in categories
            for key in (category.code, category.name)
            if key
        }
        for item in items:
            item = self._normalize_recommendation_item(item)
            category = categories_by_key.get((item.category or "").lower())
            db.add(
                ActivityRecommendation(
                    user_id=user_id,
                    category_id=category.id if category else None,
                    activity_name=item.activity_name,
                    duration_minutes=item.duration_minutes,
                    intensity=item.intensity,
                    reason=item.reason,
                    source=source,
                )
            )
        await db.flush()

    def _item_from_entity(self, item: ActivityRecommendation) -> RecommendationItemDTO:
        return self._normalize_recommendation_item(
            RecommendationItemDTO(
                activity_name=item.activity_name,
                category=item.category.code if item.category else None,
                duration_minutes=item.duration_minutes,
                intensity=item.intensity,
                reason=item.reason,
            )
        )

    def _normalize_recommendation_item(
        self,
        item: RecommendationItemDTO,
    ) -> RecommendationItemDTO:
        return item.model_copy(
            update={
                "activity_name": SPANISH_RECOMMENDATION_TEXT.get(
                    item.activity_name,
                    item.activity_name,
                ),
                "reason": SPANISH_RECOMMENDATION_TEXT.get(item.reason, item.reason),
            }
        )

    def _rule_based_recommendations(
        self,
        profile: UserProfile | None,
    ) -> list[RecommendationItemDTO]:
        goal = profile.goal if profile else Goal.MAINTAIN.value
        if goal == Goal.GAIN_MUSCLE.value:
            return [
                RecommendationItemDTO(
                    activity_name="Fuerza de cuerpo completo",
                    category="strength",
                    duration_minutes=45,
                    intensity="moderate",
                    reason="Tu objetivo prioriza ganar masa muscular y progresar en resistencia.",
                ),
                RecommendationItemDTO(
                    activity_name="Caminata inclinada suave",
                    category="cardio",
                    duration_minutes=20,
                    intensity="light",
                    reason="El cardio suave apoya la recuperacion sin quitarle foco a la fuerza.",
                ),
                RecommendationItemDTO(
                    activity_name="Movilidad y respiracion",
                    category="mobility",
                    duration_minutes=12,
                    intensity="light",
                    reason=(
                        "La movilidad ayuda a sostener la constancia y la calidad del movimiento."
                    ),
                ),
            ]
        if goal == Goal.LOSE_FAT.value:
            return [
                RecommendationItemDTO(
                    activity_name="Caminata rapida por intervalos",
                    category="cardio",
                    duration_minutes=35,
                    intensity="moderate",
                    reason="El cardio de bajo impacto ayuda a elevar el gasto energetico diario.",
                ),
                RecommendationItemDTO(
                    activity_name="Circuito basico de fuerza",
                    category="strength",
                    duration_minutes=30,
                    intensity="moderate",
                    reason="La fuerza ayuda a preservar musculo mientras pierdes grasa.",
                ),
                RecommendationItemDTO(
                    activity_name="Caminata de recuperacion",
                    category="recovery",
                    duration_minutes=15,
                    intensity="light",
                    reason="Una sesion corta mantiene el ritmo sin sumar demasiada fatiga.",
                ),
            ]
        return [
            RecommendationItemDTO(
                activity_name="Cardio mixto",
                category="cardio",
                duration_minutes=25,
                intensity="moderate",
                reason="Un acondicionamiento equilibrado encaja con una meta de mantenimiento.",
            ),
            RecommendationItemDTO(
                activity_name="Fuerza basica",
                category="strength",
                duration_minutes=35,
                intensity="moderate",
                reason="El trabajo de resistencia mantiene la fuerza y la masa magra estables.",
            ),
            RecommendationItemDTO(
                activity_name="Estiramiento y movilidad",
                category="mobility",
                duration_minutes=15,
                intensity="light",
                reason="La movilidad hace que el plan sea mas sostenible.",
            ),
        ]


recommendation_service = RecommendationService()
