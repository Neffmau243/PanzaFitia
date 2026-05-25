from decimal import Decimal
from types import SimpleNamespace

from app.domain.enums import ActivityLevel, Sex
from app.services.profile_service import profile_service


def test_calculate_bmr_accepts_float_profile_values() -> None:
    profile = SimpleNamespace(
        height_cm=175.0,
        weight_kg=72.5,
        age=30,
        sex=Sex.OTHER.value,
    )

    assert profile_service._calculate_bmr(profile) == Decimal("1590.75")


def test_calculate_daily_water_goal_uses_weight_and_activity() -> None:
    profile = SimpleNamespace(
        weight_kg=72.5,
        activity_level=ActivityLevel.MODERATELY_ACTIVE.value,
    )

    assert profile_service._calculate_daily_water_goal_ml(profile) == 3050


def test_calculate_daily_water_goal_requires_weight() -> None:
    profile = SimpleNamespace(weight_kg=None, activity_level=ActivityLevel.ATHLETE.value)

    assert profile_service._calculate_daily_water_goal_ml(profile) is None
