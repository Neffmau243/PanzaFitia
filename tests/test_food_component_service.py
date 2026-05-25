from app.services.food_component_service import food_component_service
from app.services.food_service import food_service


async def test_lomo_saltado_breakdown_uses_visible_components() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "lomo saltado",
            "components": [
                {"name": "arroz blanco", "estimated_g": 160, "confidence_level": "medium"},
                {"name": "papas fritas", "estimated_g": 130, "confidence_level": "medium"},
                {"name": "carne salteada", "estimated_g": 120, "confidence_level": "medium"},
                {"name": "huevo frito", "estimated_g": 50, "confidence_level": "high"},
            ],
        }
    )

    categories = {component.category for component in result.components}

    assert result.calories > 0
    assert categories == {"white_rice", "fried_potato", "beef", "fried_egg"}
    assert result.portion_size == "medium"
    assert any(
        option["label"] == "Mas arroz blanco"
        for component in result.components
        for option in component.adjustment_options
    )


async def test_ceviche_breakdown_does_not_invent_rice_controls() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "ceviche",
            "components": [
                {"name": "pescado", "estimated_g": 150, "confidence_level": "medium"},
                {"name": "camote", "estimated_g": 80, "confidence_level": "medium"},
                {"name": "choclo", "estimated_g": 60, "confidence_level": "medium"},
            ],
        }
    )

    categories = {component.category for component in result.components}
    labels = {
        option["label"]
        for component in result.components
        for option in component.adjustment_options
    }

    assert categories == {"fish", "sweet_potato", "corn"}
    assert "white_rice" not in categories
    assert "Mas arroz blanco" not in labels
    assert "Mas camote" in labels


async def test_dish_without_components_uses_detected_dish_as_low_confidence_lookup() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "lomo saltado",
        }
    )

    assert len(result.components) == 1
    assert result.components[0].name == "lomo saltado"
    assert result.components[0].source == "ai_dish_component"
    assert result.components[0].confidence_level == "low"
    assert result.components[0].raw_component["nutrition_lookup"]["query"] == "lomo saltado"
    assert any("ingredient-level components" in warning for warning in result.warnings)


async def test_component_lookup_name_drives_database_query_but_keeps_visible_name() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "plato casero",
            "components": [
                {
                    "name": "presa dorada",
                    "lookup_name": "cooked chicken",
                    "category": "chicken",
                    "estimated_g": 120,
                    "confidence_level": "medium",
                }
            ],
        },
    )

    component = result.components[0]

    assert component.name == "presa dorada"
    assert component.category == "chicken"
    assert component.raw_component["nutrition_lookup"]["query"] == "cooked chicken"
    assert component.lookup_name == "cooked chicken"


async def test_component_portion_range_and_preparation_are_preserved() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "almuerzo casero",
            "components": [
                {
                    "name": "arroz",
                    "lookup_name": "cooked white rice",
                    "preparation": "cooked",
                    "estimated_g": 150,
                    "min_g": 120,
                    "max_g": 180,
                    "confidence_level": "medium",
                }
            ],
        },
    )

    component = result.components[0]

    assert component.preparation == "cooked"
    assert component.estimated_g == 150
    assert component.estimated_g_min == 120
    assert component.estimated_g_max == 180
    assert component.raw_component["nutrition_lookup"]["status"] in {
        "local_fallback",
        "external_matched",
    }


async def test_cuy_component_does_not_normalize_to_chicken() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "cuy chactado",
            "components": [
                {"name": "cuy chactado", "estimated_g": 180, "confidence_level": "medium"},
            ],
        },
    )

    categories = {component.category for component in result.components}

    assert categories == {"guinea_pig"}
    assert "chicken" not in categories
    assert result.protein_g > 0


async def test_cuy_dish_without_components_does_not_invent_template_components() -> None:
    result = await food_component_service.build_breakdown(
        None,
        {
            "food_detected": True,
            "dish": "cuy frito",
        },
    )

    assert len(result.components) == 1
    assert result.components[0].name == "cuy frito"
    assert result.components[0].source == "ai_dish_component"


def test_dish_resolution_prefers_higher_confidence_candidate_generically() -> None:
    resolved = food_service._resolve_dish_name(
        {
            "food_detected": True,
            "dish": "pollo frito con papas",
            "dish_candidates": [
                {"name": "pollo frito con papas", "confidence_level": "low"},
                {"name": "cuy chactado", "confidence_level": "medium"},
            ],
            "detected_items": ["animal pequeno entero frito", "papas"],
        }
    )

    assert resolved == "cuy chactado"


def test_component_refinement_needed_for_empty_or_weak_components() -> None:
    assert food_service._needs_component_refinement({"food_detected": True, "dish": "menu"})
    assert food_service._needs_component_refinement(
        {
            "food_detected": True,
            "dish": "lomo saltado",
            "components": [{"name": "lomo saltado"}],
        }
    )
    assert food_service._needs_component_refinement(
        {
            "food_detected": True,
            "dish": "lomo saltado",
            "components": [
                {
                    "name": "arroz",
                    "lookup_name": "cooked rice",
                    "estimated_g": 150,
                },
                {
                    "name": "carne",
                    "lookup_name": "cooked beef",
                    "estimated_g": 120,
                },
            ],
        }
    )
    assert not food_service._needs_component_refinement(
        {
            "food_detected": True,
            "dish": "lomo saltado",
            "components": [
                {"name": "arroz", "lookup_name": "cooked rice", "estimated_g": 150},
                {"name": "papas fritas", "lookup_name": "fried potatoes", "estimated_g": 130},
                {"name": "carne", "lookup_name": "cooked beef", "estimated_g": 120},
                {"name": "cebolla y tomate", "estimated_g": 70},
            ],
        }
    )


def test_component_refinement_merge_replaces_weak_initial_components() -> None:
    merged = food_service._merge_component_refinement(
        {"dish": "plato casero", "components": [{"name": "plato casero"}]},
        {
            "dish": "plato casero",
            "components": [
                {"name": "arroz", "lookup_name": "cooked rice", "estimated_g": 150},
                {"name": "pollo", "lookup_name": "cooked chicken", "estimated_g": 120},
            ],
            "nutrition_warnings": ["porciones visuales aproximadas"],
        },
    )

    assert [component["lookup_name"] for component in merged["components"]] == [
        "cooked rice",
        "cooked chicken",
    ]
    assert merged["classification"]["components"] == merged["components"]
