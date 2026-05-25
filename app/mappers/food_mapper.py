from app.dtos.admin_dto import AdminFoodLogDTO
from app.dtos.food_dto import FoodLogComponentDTO, FoodLogDTO
from app.entities.food import FoodLog, FoodLogComponent


def to_food_log_component_dto(component: FoodLogComponent) -> FoodLogComponentDTO:
    raw_component = component.raw_component or {}
    nutrition_lookup = raw_component.get("nutrition_lookup") or {}
    nutrition_candidate = raw_component.get("nutrition_candidate") or {}
    visual_evidence = raw_component.get("visual_evidence")
    alternatives = raw_component.get("alternatives")
    return FoodLogComponentDTO(
        id=component.id,
        name=component.name,
        lookup_name=raw_component.get("lookup_name"),
        preparation=raw_component.get("preparation"),
        category=component.category,
        estimated_g=component.estimated_g,
        estimated_g_min=raw_component.get("estimated_g_min"),
        estimated_g_max=raw_component.get("estimated_g_max"),
        calories=component.calories,
        protein_g=component.protein_g,
        carbs_g=component.carbs_g,
        fat_g=component.fat_g,
        confidence_level=component.confidence_level,
        source=component.source,
        nutrition_food_item_id=component.nutrition_food_item_id,
        nutrition_source=component.nutrition_source,
        nutrition_source_id=component.nutrition_source_id,
        nutrition_lookup_status=nutrition_lookup.get("status"),
        nutrition_match_name=nutrition_candidate.get("display_name"),
        nutrition_attribution=nutrition_candidate.get("attribution"),
        nutrition_source_url=nutrition_candidate.get("source_url"),
        visual_evidence=(
            [str(item) for item in visual_evidence if item]
            if isinstance(visual_evidence, list)
            else ([str(visual_evidence)] if visual_evidence else [])
        ),
        reasoning=raw_component.get("reasoning")
        or raw_component.get("decision_reason")
        or raw_component.get("why_this_component"),
        alternatives=alternatives if isinstance(alternatives, list) else [],
        protein_type_confidence=raw_component.get("protein_type_confidence"),
        adjustment_options=component.adjustment_options,
    )


def to_food_log_dto(food_log: FoodLog) -> FoodLogDTO:
    dto = FoodLogDTO.model_validate(food_log)
    return dto.model_copy(
        update={
            "components": [
                to_food_log_component_dto(component) for component in food_log.components
            ]
        }
    )


def to_admin_food_log_dto(food_log: FoodLog) -> AdminFoodLogDTO:
    return AdminFoodLogDTO(
        id=food_log.id,
        user_id=food_log.user_id,
        user_email=food_log.user.email if food_log.user else None,
        photo_url=food_log.photo_url,
        dish_name=food_log.dish_name,
        calories=food_log.calories,
        protein_g=food_log.protein_g,
        carbs_g=food_log.carbs_g,
        fat_g=food_log.fat_g,
        estimated_weight_g=food_log.estimated_weight_g,
        portion_size=food_log.portion_size,
        portion_confidence=food_log.portion_confidence,
        calories_min=food_log.calories_min,
        calories_max=food_log.calories_max,
        confidence_level=food_log.confidence_level,
        ai_model=food_log.ai_model,
        analyzed_at=food_log.analyzed_at,
        created_at=food_log.created_at,
        components=[to_food_log_component_dto(component) for component in food_log.components],
    )
