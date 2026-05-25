from app.dtos.recommendation_dto import ActivityCategoryDTO, ActivityRecommendationDTO
from app.entities.activity import ActivityCategory, ActivityRecommendation


def to_category_dto(category: ActivityCategory) -> ActivityCategoryDTO:
    return ActivityCategoryDTO.model_validate(category)


def to_recommendation_dto(
    recommendation: ActivityRecommendation,
) -> ActivityRecommendationDTO:
    return ActivityRecommendationDTO(
        id=recommendation.id,
        activity_name=recommendation.activity_name,
        duration_minutes=recommendation.duration_minutes,
        intensity=recommendation.intensity,
        reason=recommendation.reason,
        source=recommendation.source,
        category=to_category_dto(recommendation.category) if recommendation.category else None,
        created_at=recommendation.created_at,
    )
