from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.enums import ConfidenceLevel
from app.domain.food_nutrition_catalog import (
    NutritionEntry,
    find_nutrition_entry,
)
from app.services.nutrition_lookup_service import nutrition_lookup_service


@dataclass
class NormalizedFoodComponent:
    name: str
    category: str | None
    estimated_g: float | None
    estimated_g_min: float | None
    estimated_g_max: float | None
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
    confidence_level: str
    source: str
    lookup_name: str | None
    preparation: str | None
    nutrition_lookup_status: str
    nutrition_food_item_id: int | None
    nutrition_source: str | None
    nutrition_source_id: str | None
    adjustment_options: list[dict[str, Any]]
    raw_component: dict[str, Any]


@dataclass
class FoodComponentBreakdown:
    components: list[NormalizedFoodComponent]
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
    estimated_weight_g: float | None
    portion_size: str | None
    portion_confidence: str
    calories_min: int
    calories_max: int
    adjustment_options: list[dict[str, Any]]
    warnings: list[str]


class FoodComponentService:
    async def build_breakdown(
        self,
        db: AsyncSession | None,
        ai_result: dict[str, Any],
    ) -> FoodComponentBreakdown:
        food_detected = bool(ai_result.get("food_detected", True))
        if not food_detected:
            return self._empty_breakdown()

        raw_components = self._extract_ai_components(ai_result)
        source = "ai_component"
        if not raw_components:
            raw_components = self._fallback_dish_components(ai_result)
            source = "ai_dish_component"

        normalized = []
        for index, component in enumerate(raw_components):
            normalized.append(
                await self.normalize_component(
                    db,
                    component,
                    source=source,
                    sort_order=index,
                )
            )
        normalized = [component for component in normalized if component.name]

        if normalized:
            await self._append_hidden_oil_if_needed(db, normalized, ai_result)

        return self.summarize(normalized)

    async def normalize_component(
        self,
        db: AsyncSession | None,
        component: dict[str, Any],
        *,
        source: str,
        sort_order: int = 0,
    ) -> NormalizedFoodComponent:
        raw_name = self._component_name(component)
        lookup_name = self._lookup_name(component) or raw_name
        raw_category = self._as_text(component.get("category"))
        entry = find_nutrition_entry(lookup_name, raw_category)
        name = raw_name or (entry.display_name if entry else "")
        category = entry.category if entry else raw_category or None
        estimated_g = self._estimated_grams(component, entry)
        confidence = self._normalize_confidence(component.get("confidence_level"))
        estimated_g_min, estimated_g_max = self._estimated_gram_range(
            component,
            estimated_g=estimated_g,
            confidence=confidence,
        )
        if estimated_g is None and estimated_g_min is not None and estimated_g_max is not None:
            estimated_g = round((estimated_g_min + estimated_g_max) / 2, 2)
        preparation = self._preparation(component)
        raw_component = dict(component)
        if lookup_name:
            raw_component["lookup_name"] = lookup_name
        if preparation:
            raw_component["preparation"] = preparation
        raw_component["estimated_g_min"] = estimated_g_min
        raw_component["estimated_g_max"] = estimated_g_max

        nutrition_resolution = await nutrition_lookup_service.resolve_component(
            db,
            name=lookup_name or name,
            category=category,
            barcode=self._as_text(component.get("barcode")) or None,
        )
        nutrition_source = None
        nutrition_source_id = None
        nutrition_food_item_id = None
        nutrition_lookup_status = "unmatched"
        if nutrition_resolution is not None and estimated_g is not None:
            nutrition = nutrition_lookup_service.macros_for_grams(
                nutrition_resolution.candidate,
                estimated_g,
            )
            nutrition_source = nutrition_resolution.candidate.source
            nutrition_source_id = nutrition_resolution.candidate.source_id
            nutrition_food_item_id = nutrition_resolution.item_id
            category = nutrition_resolution.candidate.category or category
            nutrition_lookup_status = (
                "local_fallback"
                if nutrition_resolution.candidate.source == "panza_local_seed"
                else "external_matched"
            )
            raw_component["nutrition_candidate"] = {
                "source": nutrition_source,
                "source_id": nutrition_source_id,
                "display_name": nutrition_resolution.candidate.display_name,
                "attribution": nutrition_resolution.candidate.attribution,
                "source_url": nutrition_resolution.candidate.source_url,
            }
            raw_component["nutrition_lookup"] = {
                "query": lookup_name or name,
                "category_hint": category,
                "status": nutrition_lookup_status,
                "source": nutrition_source,
            }
        else:
            nutrition = self._nutrition_from_catalog(entry, estimated_g)
            nutrition_lookup_status = (
                "local_fallback" if nutrition["calories"] else "unmatched"
            )
            raw_component["nutrition_lookup"] = {
                "query": lookup_name or name,
                "category_hint": category,
                "status": nutrition_lookup_status,
            }
        if nutrition["calories"] == 0:
            nutrition = self._nutrition_from_ai(component)
            if nutrition["calories"]:
                nutrition_lookup_status = "ai_estimate"
                raw_component["nutrition_lookup"]["status"] = nutrition_lookup_status

        raw_component["sort_order"] = sort_order
        return NormalizedFoodComponent(
            name=name[:120],
            category=category[:80] if category else None,
            estimated_g=estimated_g,
            estimated_g_min=estimated_g_min,
            estimated_g_max=estimated_g_max,
            calories=nutrition["calories"],
            protein_g=nutrition["protein_g"],
            carbs_g=nutrition["carbs_g"],
            fat_g=nutrition["fat_g"],
            confidence_level=confidence,
            source=source,
            lookup_name=lookup_name[:120] if lookup_name else None,
            preparation=preparation,
            nutrition_lookup_status=nutrition_lookup_status,
            nutrition_food_item_id=nutrition_food_item_id,
            nutrition_source=nutrition_source,
            nutrition_source_id=nutrition_source_id,
            adjustment_options=self.adjustment_options(
                name=name,
                entry=entry,
                estimated_g=estimated_g,
            ),
            raw_component=raw_component,
        )

    def summarize(self, components: list[NormalizedFoodComponent]) -> FoodComponentBreakdown:
        calories = min(sum(component.calories for component in components), 5000)
        protein_g = min(round(sum(component.protein_g for component in components), 2), 500)
        carbs_g = min(round(sum(component.carbs_g for component in components), 2), 800)
        fat_g = min(round(sum(component.fat_g for component in components), 2), 500)
        weights = [
            component.estimated_g
            for component in components
            if component.estimated_g is not None
        ]
        estimated_weight_g = round(sum(weights), 2) if weights else None
        portion_confidence = self._overall_confidence(components)
        calories_min, calories_max = self._calorie_range(calories, portion_confidence)
        warnings = self._warnings(components)

        return FoodComponentBreakdown(
            components=components,
            calories=calories,
            protein_g=protein_g,
            carbs_g=carbs_g,
            fat_g=fat_g,
            estimated_weight_g=estimated_weight_g,
            portion_size=self._portion_size(estimated_weight_g),
            portion_confidence=portion_confidence,
            calories_min=calories_min,
            calories_max=calories_max,
            adjustment_options=self._dish_adjustment_options(),
            warnings=warnings,
        )

    def adjustment_options(
        self,
        *,
        name: str,
        entry: NutritionEntry | None,
        estimated_g: float | None,
    ) -> list[dict[str, Any]]:
        label_name = name or (entry.display_name if entry else "componente")
        step_g = entry.step_g if entry else 50

        if entry and entry.category == "fried_egg":
            return [
                {"type": "component_set_g", "label": f"Sin {label_name}", "set_g": 0},
                {"type": "component_set_g", "label": f"1 {label_name}", "set_g": 50},
                {"type": "component_set_g", "label": f"2 {label_name}", "set_g": 100},
            ]

        options = [
            {
                "type": "component_delta_g",
                "label": f"Menos {label_name}",
                "delta_g": -step_g,
            },
            {
                "type": "component_delta_g",
                "label": f"Mas {label_name}",
                "delta_g": step_g,
            },
            {"type": "component_set_g", "label": f"Sin {label_name}", "set_g": 0},
        ]
        if estimated_g and estimated_g > 0:
            options.append(
                {
                    "type": "component_set_g",
                    "label": f"Doble {label_name}",
                    "set_g": round(estimated_g * 2, 2),
                }
            )
        return options

    def _extract_ai_components(self, ai_result: dict[str, Any]) -> list[dict[str, Any]]:
        raw_components = ai_result.get("components")
        if raw_components is None:
            classification = ai_result.get("classification")
            if isinstance(classification, dict):
                raw_components = classification.get("components")

        if not isinstance(raw_components, list):
            return []

        components = []
        for item in raw_components:
            if isinstance(item, dict):
                components.append(item)
            elif item:
                components.append({"name": str(item)})
        return components

    def _fallback_dish_components(self, ai_result: dict[str, Any]) -> list[dict[str, Any]]:
        dish_name = self._as_text(ai_result.get("dish") or ai_result.get("dish_name"))
        if not dish_name:
            return []
        fallback = {
            "name": dish_name,
            "lookup_name": dish_name,
            "estimated_g": self._safe_float(
                ai_result.get("estimated_weight_g") or ai_result.get("portion_g"),
                upper=2000,
            ),
            "preparation": "unknown",
            "confidence_level": ConfidenceLevel.LOW.value,
        }
        return [fallback]

    async def _append_hidden_oil_if_needed(
        self,
        db: AsyncSession | None,
        components: list[NormalizedFoodComponent],
        ai_result: dict[str, Any],
    ) -> None:
        has_oil = any(component.category == "cooking_oil" for component in components)
        hidden_factors = ai_result.get("hidden_calorie_factors")
        if has_oil or not isinstance(hidden_factors, list):
            return
        has_hidden_oil = any(
            "aceite" in str(item).lower() or "oil" in str(item).lower()
            for item in hidden_factors
        )
        if has_hidden_oil:
            oil = await self.normalize_component(
                db,
                {
                    "name": "aceite o salsa",
                    "category": "cooking_oil",
                    "estimated_g": 8,
                    "confidence_level": ConfidenceLevel.LOW.value,
                },
                source="hidden_factor",
                sort_order=len(components),
            )
            components.append(oil)

    def _component_name(self, component: dict[str, Any]) -> str:
        for key in ("name", "component", "item", "ingredient"):
            value = self._as_text(component.get(key))
            if value:
                return value
        return ""

    def _lookup_name(self, component: dict[str, Any]) -> str:
        for key in ("lookup_name", "search_term", "external_search_term", "database_query"):
            value = self._as_text(component.get(key))
            if value:
                return value
        aliases = component.get("external_search_terms")
        if isinstance(aliases, list):
            for alias in aliases:
                value = self._as_text(alias)
                if value:
                    return value
        return ""

    def _estimated_grams(
        self,
        component: dict[str, Any],
        entry: NutritionEntry | None,
    ) -> float | None:
        for key in ("estimated_g", "grams", "weight_g", "portion_g"):
            value = self._safe_float(component.get(key), upper=2000)
            if value is not None:
                return value
        if entry is not None:
            return entry.default_g
        return None

    def _estimated_gram_range(
        self,
        component: dict[str, Any],
        *,
        estimated_g: float | None,
        confidence: str,
    ) -> tuple[float | None, float | None]:
        min_g = self._first_float(component, ("min_g", "estimated_g_min", "grams_min"), upper=2000)
        max_g = self._first_float(component, ("max_g", "estimated_g_max", "grams_max"), upper=2000)
        if min_g is not None and max_g is not None:
            return (min(min_g, max_g), max(min_g, max_g))

        if estimated_g is None:
            return min_g, max_g

        margin_by_confidence = {
            ConfidenceLevel.HIGH.value: 0.15,
            ConfidenceLevel.MEDIUM.value: 0.25,
            ConfidenceLevel.LOW.value: 0.40,
        }
        margin = margin_by_confidence.get(confidence, 0.25)
        fallback_min = round(max(0, estimated_g * (1 - margin)), 2)
        fallback_max = round(estimated_g * (1 + margin), 2)
        lower = min_g if min_g is not None else fallback_min
        upper = max_g if max_g is not None else fallback_max
        return lower, upper

    def _preparation(self, component: dict[str, Any]) -> str | None:
        value = self._as_text(component.get("preparation") or component.get("cooking_method"))
        if not value:
            return None
        return value.lower()[:40]

    def _nutrition_from_catalog(
        self,
        entry: NutritionEntry | None,
        estimated_g: float | None,
    ) -> dict[str, float | int]:
        if entry is None or estimated_g is None:
            return {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0}
        factor = estimated_g / 100
        return {
            "calories": int(round(entry.calories_per_100g * factor)),
            "protein_g": round(entry.protein_g_per_100g * factor, 2),
            "carbs_g": round(entry.carbs_g_per_100g * factor, 2),
            "fat_g": round(entry.fat_g_per_100g * factor, 2),
        }

    def _nutrition_from_ai(self, component: dict[str, Any]) -> dict[str, float | int]:
        return {
            "calories": int(round(self._safe_float(component.get("calories"), upper=5000) or 0)),
            "protein_g": self._safe_float(component.get("protein_g"), upper=500) or 0,
            "carbs_g": self._safe_float(component.get("carbs_g"), upper=800) or 0,
            "fat_g": self._safe_float(component.get("fat_g"), upper=500) or 0,
        }

    def _overall_confidence(self, components: list[NormalizedFoodComponent]) -> str:
        if not components:
            return ConfidenceLevel.LOW.value
        values = [component.confidence_level for component in components]
        if ConfidenceLevel.LOW.value in values:
            return ConfidenceLevel.LOW.value
        if ConfidenceLevel.MEDIUM.value in values:
            return ConfidenceLevel.MEDIUM.value
        return ConfidenceLevel.HIGH.value

    def _calorie_range(self, calories: int, confidence: str) -> tuple[int, int]:
        if calories <= 0:
            return 0, 0
        margin_by_confidence = {
            ConfidenceLevel.HIGH.value: Decimal("0.10"),
            ConfidenceLevel.MEDIUM.value: Decimal("0.18"),
            ConfidenceLevel.LOW.value: Decimal("0.28"),
        }
        margin = margin_by_confidence.get(confidence, Decimal("0.20"))
        value = Decimal(calories)
        lower = (value * (Decimal("1") - margin)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        upper = (value * (Decimal("1") + margin)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        return int(lower), min(int(upper), 5000)

    def _portion_size(self, estimated_weight_g: float | None) -> str | None:
        if estimated_weight_g is None:
            return None
        if estimated_weight_g < 300:
            return "small"
        if estimated_weight_g < 650:
            return "medium"
        return "large"

    def _dish_adjustment_options(self) -> list[dict[str, Any]]:
        return [
            {"type": "portion_scale", "label": "Porcion pequena", "multiplier": 0.75},
            {"type": "portion_scale", "label": "Porcion normal", "multiplier": 1.0},
            {"type": "portion_scale", "label": "Porcion grande", "multiplier": 1.25},
        ]

    def _warnings(self, components: list[NormalizedFoodComponent]) -> list[str]:
        warnings = []
        if any(component.nutrition_source is None for component in components):
            warnings.append(
                "Some components were not matched to an external nutrition provider; "
                "local or AI fallback was used."
            )
        if any(component.source == "ai_dish_component" for component in components):
            warnings.append(
                "The image model did not return ingredient-level components; "
                "the detected dish was used as a low-confidence lookup."
            )
        if any(component.confidence_level == ConfidenceLevel.LOW.value for component in components):
            warnings.append("Some component portions have low visual confidence.")
        return warnings

    def _normalize_confidence(self, value: object) -> str:
        parsed = str(value or ConfidenceLevel.MEDIUM.value).lower()
        allowed = {item.value for item in ConfidenceLevel}
        return parsed if parsed in allowed else ConfidenceLevel.MEDIUM.value

    def _safe_float(self, value: object, *, upper: float) -> float | None:
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return None
        return max(0, min(parsed, upper))

    def _first_float(
        self,
        component: dict[str, Any],
        keys: tuple[str, ...],
        *,
        upper: float,
    ) -> float | None:
        for key in keys:
            value = self._safe_float(component.get(key), upper=upper)
            if value is not None:
                return value
        return None

    def _as_text(self, value: object) -> str:
        return str(value).strip() if value not in (None, "") else ""

    def _empty_breakdown(self) -> FoodComponentBreakdown:
        return FoodComponentBreakdown(
            components=[],
            calories=0,
            protein_g=0,
            carbs_g=0,
            fat_g=0,
            estimated_weight_g=None,
            portion_size=None,
            portion_confidence=ConfidenceLevel.LOW.value,
            calories_min=0,
            calories_max=0,
            adjustment_options=[],
            warnings=[],
        )


food_component_service = FoodComponentService()
