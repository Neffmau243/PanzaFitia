from decimal import Decimal
from types import SimpleNamespace

from app.domain.enums import ActivityLevel, Goal
from app.services.recommendation_service import recommendation_service


def test_rule_based_recommendations_are_spanish_and_goal_aligned() -> None:
    profile = SimpleNamespace(goal=Goal.LOSE_FAT.value)

    items = recommendation_service._rule_based_recommendations(profile)

    assert items[0].activity_name == "Caminata rapida por intervalos"
    assert items[0].category == "cardio"
    assert "gasto energetico" in items[0].reason
    assert all("session" not in item.activity_name.lower() for item in items)


def test_recommendation_context_includes_profile_targets() -> None:
    profile = SimpleNamespace(
        height_cm=180,
        weight_kg=Decimal("75"),
        age=28,
        sex="other",
        goal=Goal.GAIN_MUSCLE.value,
        activity_level=ActivityLevel.MODERATELY_ACTIVE.value,
        body_fat_percentage=None,
        bmr=Decimal("1700"),
        tdee=Decimal("2635"),
        daily_calorie_goal=2935,
        daily_protein_goal_g=Decimal("135"),
        daily_carbs_goal_g=Decimal("360"),
        daily_fat_goal_g=Decimal("81"),
    )

    context = recommendation_service._build_context(profile, categories=[], food_logs=[])

    assert context["profile"]["goal"] == Goal.GAIN_MUSCLE.value
    assert context["profile"]["activity_level"] == ActivityLevel.MODERATELY_ACTIVE.value
    assert context["profile"]["daily_calorie_goal"] == 2935
    assert context["profile"]["daily_protein_goal_g"] == Decimal("135")
