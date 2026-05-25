from app.domain.food_nutrition_catalog import find_nutrition_entry
from app.services.nutrition_lookup_service import NutritionCandidate, nutrition_lookup_service


def candidate(display_name: str) -> NutritionCandidate:
    return NutritionCandidate(
        source="test",
        source_id=display_name,
        normalized_name=display_name.lower(),
        display_name=display_name,
        category=None,
        brand_name=None,
        calories_per_100g=100,
        protein_g_per_100g=10,
        carbs_g_per_100g=0,
        fat_g_per_100g=4,
        attribution="test",
        source_url=None,
        raw_payload={},
    )


def test_cuy_relevance_rejects_usda_false_positive() -> None:
    assert not nutrition_lookup_service._is_relevant_candidate(
        candidate("BROCCOLI CUIS"),
        name="cuy chactado",
        category="guinea_pig",
    )


def test_cuy_relevance_rejects_guinea_hen() -> None:
    assert not nutrition_lookup_service._is_relevant_candidate(
        candidate("Guinea hen, meat and skin, raw"),
        name="guinea pig meat",
        category="guinea_pig",
    )


def test_cuy_relevance_accepts_explicit_cuy_match() -> None:
    assert nutrition_lookup_service._is_relevant_candidate(
        candidate("Cuy chactado"),
        name="cuy chactado",
        category="guinea_pig",
    )


def test_common_external_candidate_still_matches_by_terms() -> None:
    assert nutrition_lookup_service._is_relevant_candidate(
        candidate("Potatoes, french fried, all types, cooked"),
        name="papas fritas",
        category="fried_potato",
    )


def test_provider_queries_include_external_regional_aliases() -> None:
    queries = nutrition_lookup_service._provider_queries(
        name="cuy frito",
        category="guinea_pig",
    )

    assert queries == ["cuy frito", "cuy", "cuy chactado", "guinea pig meat"]


def test_habas_are_not_normalized_as_frejoles() -> None:
    entry = find_nutrition_entry("habas cocidas")

    assert entry is not None
    assert entry.category == "broad_beans"


def test_edamam_is_disabled_by_default_even_when_credentials_exist() -> None:
    status = nutrition_lookup_service.provider_status()["edamam"]

    assert status["enabled"] is False
    assert status["daily_limit"] == 0
    assert nutrition_lookup_service._edamam_can_call() is False


def test_edamam_cache_is_not_allowed_when_provider_is_disabled() -> None:
    assert nutrition_lookup_service._cached_source_allowed("edamam") is False
    assert nutrition_lookup_service._cached_source_allowed("usda_fdc") is True
