from app.services.food_service import food_service


def test_regional_dish_with_missing_expected_side_triggers_visual_refinement() -> None:
    ai_result = {
        "food_detected": True,
        "dish": "cuy chactado",
        "components": [
            {"name": "cuy chactado", "estimated_g": 220, "confidence_level": "medium"},
            {"name": "habas", "estimated_g": 120, "confidence_level": "medium"},
            {"name": "ensalada", "estimated_g": 80, "confidence_level": "medium"},
        ],
    }

    assert food_service._needs_component_refinement(ai_result)


def test_regional_dish_with_core_components_skips_extra_refinement() -> None:
    ai_result = {
        "food_detected": True,
        "dish": "cuy chactado",
        "components": [
            {"name": "cuy chactado", "estimated_g": 220, "confidence_level": "medium"},
            {"name": "papa cocida", "estimated_g": 120, "confidence_level": "medium"},
            {"name": "ensalada", "estimated_g": 80, "confidence_level": "medium"},
        ],
    }

    assert not food_service._needs_component_refinement(ai_result)


def test_protein_component_without_visual_evidence_needs_validation() -> None:
    ai_result = {
        "food_detected": True,
        "dish": "plato criollo",
        "components": [
            {
                "name": "pollo frito",
                "lookup_name": "fried chicken",
                "category": "chicken",
                "estimated_g": 160,
                "confidence_level": "high",
            }
        ],
    }

    assert food_service._needs_component_validation(ai_result)


def test_protein_component_with_evidence_and_high_confidence_skips_validation() -> None:
    ai_result = {
        "food_detected": True,
        "dish": "plato criollo",
        "components": [
            {
                "name": "pollo frito",
                "lookup_name": "fried chicken",
                "category": "chicken",
                "estimated_g": 160,
                "confidence_level": "high",
                "protein_type_confidence": "high",
                "visual_evidence": ["piel dorada visible y carne clara"],
                "reasoning": "La pieza muestra piel de ave y fibras claras.",
                "alternatives": [],
            }
        ],
    }

    assert not food_service._needs_component_validation(ai_result)


def test_uncertainty_rules_lower_meat_confidence_without_protein_confidence() -> None:
    adjusted = food_service._apply_component_uncertainty_rules(
        {
            "food_detected": True,
            "dish": "plato criollo",
            "components": [
                {
                    "name": "carne frita",
                    "lookup_name": "fried pork",
                    "category": "pork",
                    "estimated_g": 160,
                    "confidence_level": "high",
                }
            ],
        }
    )

    component = adjusted["components"][0]
    assert component["confidence_level"] == "low"
    assert component["protein_type_confidence"] == "low"


def test_component_validation_merge_preserves_portion_and_adds_evidence() -> None:
    merged = food_service._merge_component_validation(
        {
            "dish": "plato criollo",
            "components": [
                {
                    "name": "carne frita",
                    "lookup_name": "fried pork",
                    "category": "pork",
                    "estimated_g": 160,
                    "confidence_level": "high",
                }
            ],
        },
        {
            "dish": "plato criollo",
            "components": [
                {
                    "name": "pollo frito",
                    "lookup_name": "fried chicken",
                    "category": "chicken",
                    "confidence_level": "medium",
                    "protein_type_confidence": "medium",
                    "visual_evidence": ["carne clara con borde dorado"],
                    "reasoning": "La textura se parece mas a pollo que a cerdo.",
                    "alternatives": [
                        {
                            "name": "cerdo frito",
                            "lookup_name": "fried pork",
                            "confidence_level": "low",
                            "why_possible": "La fritura oculta parte de la fibra.",
                        }
                    ],
                }
            ],
        },
    )

    component = merged["components"][0]
    assert component["name"] == "pollo frito"
    assert component["estimated_g"] == 160
    assert component["protein_type_confidence"] == "medium"
    assert component["alternatives"][0]["lookup_name"] == "fried pork"


def test_low_confidence_analysis_can_use_learning_hints() -> None:
    assert food_service._should_consider_learning_hints(
        {
            "food_detected": True,
            "dish": "plato regional desconocido",
            "confidence_level": "low",
            "components": [],
        }
    )


def test_learning_terms_remove_noise_and_keep_food_words() -> None:
    terms = food_service._learning_terms(
        "era pollo con habas y papa sancochada",
        "plato casero",
        ["fried chicken", "broad beans"],
    )

    assert "pollo" in terms
    assert "habas" in terms
    assert "papa" in terms
    assert "plato" not in terms
