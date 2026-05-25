from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.domain.food_nutrition_catalog import (
    NUTRITION_CATALOG,
    NutritionEntry,
    find_nutrition_entry,
    normalize_food_text,
)
from app.repositories.nutrition_repository import nutrition_food_item_repository

settings = get_settings()

STOPWORDS = {
    "a",
    "al",
    "and",
    "con",
    "de",
    "del",
    "el",
    "en",
    "la",
    "las",
    "los",
    "o",
    "of",
    "or",
    "the",
    "y",
}

CATEGORY_PROVIDER_QUERIES = {
    "white_rice": ("rice white cooked",),
    "fried_rice": ("fried rice", "arroz chaufa"),
    "fried_potato": ("potatoes french fried", "french fries"),
    "boiled_potato": ("potato boiled",),
    "sweet_potato": ("sweet potato cooked", "camote"),
    "corn": ("corn sweet cooked", "choclo"),
    "beef": ("beef cooked lean",),
    "chicken": ("chicken cooked",),
    "fish": ("fish raw",),
    "seafood": ("shrimp cooked",),
    "fried_egg": ("egg fried",),
    "vegetable_sauce": ("onion tomato raw",),
    "cooking_oil": ("vegetable oil",),
    "beans": ("beans cooked", "frejoles cooked"),
    "broad_beans": ("broad beans cooked", "fava beans cooked", "habas cocidas"),
    "green_noodles": ("pasta cooked pesto", "tallarines verdes"),
    "avocado": ("avocado raw", "palta"),
    "salad": ("lettuce raw",),
    "guinea_pig": ("cuy", "cuy chactado", "guinea pig meat"),
}


@dataclass
class NutritionCandidate:
    source: str
    source_id: str
    normalized_name: str
    display_name: str
    category: str | None
    brand_name: str | None
    calories_per_100g: float
    protein_g_per_100g: float
    carbs_g_per_100g: float
    fat_g_per_100g: float
    attribution: str
    source_url: str | None
    raw_payload: dict[str, Any]


@dataclass
class ResolvedNutrition:
    candidate: NutritionCandidate
    item_id: int | None


class NutritionLookupService:
    def __init__(self) -> None:
        self._edamam_call_count = 0
        self._edamam_call_day = ""

    async def resolve_component(
        self,
        db: AsyncSession | None,
        *,
        name: str,
        category: str | None = None,
        barcode: str | None = None,
    ) -> ResolvedNutrition | None:
        entry = find_nutrition_entry(name, category)
        normalized_category = entry.category if entry else normalize_food_text(category) or None
        normalized_name = normalize_food_text(name)

        if db is not None:
            cached = await self._cached_item(
                db,
                normalized_name=normalized_name,
                category=normalized_category,
                allow_category_fallback=False,
            )
            if (
                cached is not None
                and self._cached_source_allowed(cached.source)
                and (
                    cached.source != "panza_local_seed"
                    or not settings.NUTRITION_EXTERNAL_LOOKUP_ENABLED
                )
            ):
                return ResolvedNutrition(
                    candidate=self._candidate_from_cache(cached),
                    item_id=cached.id,
                )

        candidate = None
        if settings.NUTRITION_EXTERNAL_LOOKUP_ENABLED and db is not None:
            if barcode and settings.OPEN_FOOD_FACTS_ENABLED:
                candidate = await self.lookup_open_food_facts_barcode(
                    barcode,
                    category=normalized_category,
                )
            if candidate is None and settings.USDA_FDC_ENABLED:
                candidate = await self.lookup_usda(
                    name=name,
                    category=normalized_category,
                )
            if candidate is None and settings.OPEN_FOOD_FACTS_ENABLED:
                candidate = await self.lookup_open_food_facts_text(
                    name=name,
                    category=normalized_category,
                )
            if candidate is None and self._edamam_can_call():
                candidate = await self.lookup_edamam(
                    name=name,
                    category=normalized_category,
                )

        if candidate is None and db is not None:
            cached = await self._cached_item(
                db,
                normalized_name=normalized_name,
                category=normalized_category,
                allow_category_fallback=True,
            )
            if cached is not None and self._cached_source_allowed(cached.source):
                return ResolvedNutrition(
                    candidate=self._candidate_from_cache(cached),
                    item_id=cached.id,
                )

        if candidate is None and entry is not None:
            candidate = self._candidate_from_local_entry(entry)
        if candidate is None:
            return None

        item_id = None
        if db is not None:
            item = await nutrition_food_item_repository.upsert_from_candidate(db, candidate)
            item_id = item.id
        return ResolvedNutrition(candidate=candidate, item_id=item_id)

    async def lookup_usda(
        self,
        *,
        name: str,
        category: str | None = None,
    ) -> NutritionCandidate | None:
        candidates: list[NutritionCandidate] = []
        try:
            async with httpx.AsyncClient(timeout=self._timeout()) as client:
                for query in self._provider_queries(name=name, category=category):
                    params = {
                        "api_key": settings.USDA_FDC_API_KEY or "DEMO_KEY",
                        "query": query,
                        "pageSize": 8,
                    }
                    response = await client.get(
                        f"{settings.USDA_FDC_BASE_URL.rstrip('/')}/foods/search",
                        params=params,
                    )
                    response.raise_for_status()
                    foods = response.json().get("foods")
                    if not isinstance(foods, list):
                        continue
                    for food in foods:
                        candidate = self._candidate_from_usda_food(food, category=category)
                        if candidate is not None and self._is_relevant_candidate(
                            candidate,
                            name=name,
                            category=category,
                        ):
                            candidates.append(candidate)
        except httpx.HTTPError:
            return None

        return self._best_candidate(candidates, name=name, category=category)

    async def lookup_open_food_facts_barcode(
        self,
        barcode: str,
        *,
        category: str | None = None,
    ) -> NutritionCandidate | None:
        clean_barcode = "".join(char for char in barcode if char.isdigit())
        if not clean_barcode:
            return None
        headers = {"User-Agent": settings.OPEN_FOOD_FACTS_USER_AGENT}
        try:
            async with httpx.AsyncClient(timeout=self._timeout(), headers=headers) as client:
                response = await client.get(
                    f"{settings.OPEN_FOOD_FACTS_BASE_URL.rstrip('/')}/api/v2/product/"
                    f"{clean_barcode}.json"
                )
            response.raise_for_status()
        except httpx.HTTPError:
            return None

        data = response.json()
        if data.get("status") != 1 or not isinstance(data.get("product"), dict):
            return None
        return self._candidate_from_open_food_facts_product(
            data["product"],
            barcode=clean_barcode,
            category=category,
        )

    async def lookup_open_food_facts_text(
        self,
        *,
        name: str,
        category: str | None = None,
    ) -> NutritionCandidate | None:
        headers = {"User-Agent": settings.OPEN_FOOD_FACTS_USER_AGENT}
        candidates: list[NutritionCandidate] = []
        try:
            async with httpx.AsyncClient(timeout=self._timeout(), headers=headers) as client:
                for query in self._provider_queries(name=name, category=category):
                    response = await client.get(
                        f"{settings.OPEN_FOOD_FACTS_BASE_URL.rstrip('/')}/cgi/search.pl",
                        params={
                            "search_terms": query,
                            "search_simple": 1,
                            "action": "process",
                            "json": 1,
                            "page_size": 8,
                            "fields": (
                                "code,_id,product_name,generic_name,brands,nutriments,"
                                "categories,categories_tags,url"
                            ),
                        },
                    )
                    response.raise_for_status()
                    products = response.json().get("products")
                    if not isinstance(products, list):
                        continue
                    for product in products:
                        if not isinstance(product, dict):
                            continue
                        barcode = str(product.get("code") or product.get("_id") or "")
                        candidate = self._candidate_from_open_food_facts_product(
                            product,
                            barcode=barcode,
                            category=category,
                        )
                        if candidate is not None and self._is_relevant_candidate(
                            candidate,
                            name=name,
                            category=category,
                        ):
                            candidates.append(candidate)
        except httpx.HTTPError:
            return None

        return self._best_candidate(candidates, name=name, category=category)

    async def lookup_edamam(
        self,
        *,
        name: str,
        category: str | None = None,
    ) -> NutritionCandidate | None:
        if not self._edamam_can_call() or not self._consume_edamam_quota():
            return None
        try:
            async with httpx.AsyncClient(timeout=self._timeout()) as client:
                response = await client.get(
                    f"{settings.EDAMAM_BASE_URL.rstrip('/')}/api/food-database/v2/parser",
                    params={
                        "app_id": settings.EDAMAM_APP_ID,
                        "app_key": settings.EDAMAM_APP_KEY,
                        "ingr": name,
                        "nutrition-type": "logging",
                    },
                )
            response.raise_for_status()
        except httpx.HTTPError:
            return None

        hints = response.json().get("hints")
        if not isinstance(hints, list) or not hints:
            return None
        candidates = []
        for hint in hints[:8]:
            food = hint.get("food") if isinstance(hint, dict) else None
            if not isinstance(food, dict):
                continue
            candidate = self._candidate_from_edamam_food(
                food,
                category=category,
                fallback_name=name,
            )
            if candidate is not None and self._is_relevant_candidate(
                candidate,
                name=name,
                category=category,
            ):
                candidates.append(candidate)
        return self._best_candidate(candidates, name=name, category=category)

    def provider_status(self) -> dict[str, Any]:
        edamam_limit = max(0, settings.EDAMAM_DAILY_LIMIT)
        edamam_remaining = max(0, edamam_limit - self._current_edamam_call_count())
        return {
            "external_lookup_enabled": settings.NUTRITION_EXTERNAL_LOOKUP_ENABLED,
            "usda_fdc": {
                "configured": bool(settings.USDA_FDC_API_KEY),
                "enabled": settings.USDA_FDC_ENABLED,
                "using_demo_key": settings.USDA_FDC_API_KEY == "DEMO_KEY",
                "base_url": settings.USDA_FDC_BASE_URL,
            },
            "open_food_facts": {
                "configured": True,
                "enabled": settings.OPEN_FOOD_FACTS_ENABLED,
                "supports_barcode": True,
                "supports_text_search": True,
                "base_url": settings.OPEN_FOOD_FACTS_BASE_URL,
                "user_agent": settings.OPEN_FOOD_FACTS_USER_AGENT,
            },
            "peruvian_local": {
                "configured": True,
                "role": "fallback when external providers have no relevant regional match",
                "note": (
                    "Seeded regional cache in nutrition_food_items; external providers are "
                    "tried first when enabled."
                ),
            },
            "edamam": {
                "configured": bool(settings.EDAMAM_APP_ID and settings.EDAMAM_APP_KEY),
                "enabled": settings.EDAMAM_ENABLED,
                "daily_limit": edamam_limit,
                "remaining_today": edamam_remaining,
                "billing_guard": (
                    "Disabled by default. Panza will not call or reuse Edamam data unless "
                    "EDAMAM_ENABLED=true."
                ),
                "role": "optional paid/free-plan fallback, never required for core analysis",
            },
            "resolution_order": [
                "nutrition_food_items cache exact name",
                "Open Food Facts barcode when barcode is present",
                "USDA FoodData Central text search when enabled",
                "Open Food Facts text search when enabled",
                "Edamam only when EDAMAM_ENABLED=true and EDAMAM_DAILY_LIMIT allows it",
                "nutrition_food_items cache category fallback",
                "Panza seeded regional cache",
            ],
        }

    def _cached_source_allowed(self, source: str | None) -> bool:
        if source == "edamam":
            return bool(
                settings.EDAMAM_ENABLED
                and settings.EDAMAM_APP_ID
                and settings.EDAMAM_APP_KEY
            )
        if source == "usda_fdc":
            return settings.USDA_FDC_ENABLED
        if source == "open_food_facts":
            return settings.OPEN_FOOD_FACTS_ENABLED
        return True

    def _edamam_can_call(self) -> bool:
        return bool(
            settings.EDAMAM_ENABLED
            and settings.EDAMAM_APP_ID
            and settings.EDAMAM_APP_KEY
            and settings.EDAMAM_DAILY_LIMIT > 0
        )

    def _consume_edamam_quota(self) -> bool:
        if not self._edamam_can_call():
            return False
        today = datetime.now(UTC).date().isoformat()
        if self._edamam_call_day != today:
            self._edamam_call_day = today
            self._edamam_call_count = 0
        if self._edamam_call_count >= settings.EDAMAM_DAILY_LIMIT:
            return False
        self._edamam_call_count += 1
        return True

    def _current_edamam_call_count(self) -> int:
        today = datetime.now(UTC).date().isoformat()
        if self._edamam_call_day != today:
            return 0
        return self._edamam_call_count

    async def _cached_item(
        self,
        db: AsyncSession,
        *,
        normalized_name: str,
        category: str | None,
        allow_category_fallback: bool,
    ):
        if not normalized_name and not category:
            return None
        if normalized_name:
            cached_items = await nutrition_food_item_repository.find_by_name(
                db,
                normalized_name=normalized_name,
                category=category,
                limit=1,
            )
            if cached_items:
                return cached_items[0]
        if allow_category_fallback and category:
            category_items = await nutrition_food_item_repository.find_by_category(
                db,
                category=category,
                limit=1,
            )
            return category_items[0] if category_items else None
        return None

    def _candidate_from_cache(self, item) -> NutritionCandidate:
        return NutritionCandidate(
            source=item.source,
            source_id=item.source_id,
            normalized_name=item.normalized_name,
            display_name=item.display_name,
            category=item.category,
            brand_name=item.brand_name,
            calories_per_100g=float(item.calories_per_100g),
            protein_g_per_100g=float(item.protein_g_per_100g),
            carbs_g_per_100g=float(item.carbs_g_per_100g),
            fat_g_per_100g=float(item.fat_g_per_100g),
            attribution=item.attribution or item.source,
            source_url=item.source_url,
            raw_payload=item.raw_payload,
        )

    def _candidate_from_usda_food(
        self,
        food: dict[str, Any],
        *,
        category: str | None,
    ) -> NutritionCandidate | None:
        nutrients = food.get("foodNutrients")
        if not isinstance(nutrients, list):
            return None
        calories = self._usda_nutrient_value(nutrients, nutrient_ids={1008}, require_kcal=True)
        protein = self._usda_nutrient_value(nutrients, nutrient_ids={1003})
        fat = self._usda_nutrient_value(nutrients, nutrient_ids={1004})
        carbs = self._usda_nutrient_value(nutrients, nutrient_ids={1005})
        if calories is None or calories <= 0:
            return None

        fdc_id = str(food.get("fdcId") or "")
        description = str(food.get("description") or food.get("lowercaseDescription") or "")
        if not fdc_id or not description:
            return None
        return NutritionCandidate(
            source="usda_fdc",
            source_id=fdc_id,
            normalized_name=normalize_food_text(description),
            display_name=description[:180],
            category=category,
            brand_name=food.get("brandOwner") or food.get("brandName"),
            calories_per_100g=calories,
            protein_g_per_100g=protein or 0,
            carbs_g_per_100g=carbs or 0,
            fat_g_per_100g=fat or 0,
            attribution="USDA FoodData Central",
            source_url=f"https://fdc.nal.usda.gov/food-details/{fdc_id}/nutrients",
            raw_payload=food,
        )

    def _candidate_from_open_food_facts_product(
        self,
        product: dict[str, Any],
        *,
        barcode: str,
        category: str | None,
    ) -> NutritionCandidate | None:
        nutriments = product.get("nutriments")
        if not isinstance(nutriments, dict):
            return None
        calories = self._safe_float(
            nutriments.get("energy-kcal_100g") or nutriments.get("energy-kcal")
        )
        protein = self._safe_float(nutriments.get("proteins_100g"))
        carbs = self._safe_float(nutriments.get("carbohydrates_100g"))
        fat = self._safe_float(nutriments.get("fat_100g"))
        if calories is None or calories <= 0:
            return None
        name = str(product.get("product_name") or product.get("generic_name") or barcode)
        return NutritionCandidate(
            source="open_food_facts",
            source_id=barcode[:160] or normalize_food_text(name)[:160],
            normalized_name=normalize_food_text(name),
            display_name=name[:180],
            category=category,
            brand_name=product.get("brands"),
            calories_per_100g=calories,
            protein_g_per_100g=protein or 0,
            carbs_g_per_100g=carbs or 0,
            fat_g_per_100g=fat or 0,
            attribution="Open Food Facts contributors",
            source_url=f"https://world.openfoodfacts.org/product/{barcode}",
            raw_payload=product,
        )

    def _candidate_from_edamam_food(
        self,
        food: dict[str, Any],
        *,
        category: str | None,
        fallback_name: str,
    ) -> NutritionCandidate | None:
        nutrients = food.get("nutrients") or {}
        calories = self._safe_float(nutrients.get("ENERC_KCAL"))
        protein = self._safe_float(nutrients.get("PROCNT"))
        carbs = self._safe_float(nutrients.get("CHOCDF"))
        fat = self._safe_float(nutrients.get("FAT"))
        if calories is None or calories <= 0:
            return None
        source_id = str(
            food.get("foodId") or normalize_food_text(food.get("label")) or fallback_name
        )
        label = str(food.get("label") or fallback_name)
        return NutritionCandidate(
            source="edamam",
            source_id=source_id[:160],
            normalized_name=normalize_food_text(label),
            display_name=label[:180],
            category=category,
            brand_name=None,
            calories_per_100g=calories,
            protein_g_per_100g=protein or 0,
            carbs_g_per_100g=carbs or 0,
            fat_g_per_100g=fat or 0,
            attribution="Edamam",
            source_url="https://developer.edamam.com/food-database-api",
            raw_payload=food,
        )

    def _candidate_from_local_entry(self, entry: NutritionEntry) -> NutritionCandidate:
        return NutritionCandidate(
            source="panza_local_seed",
            source_id=entry.category,
            normalized_name=normalize_food_text(entry.display_name),
            display_name=entry.display_name,
            category=entry.category,
            brand_name=None,
            calories_per_100g=entry.calories_per_100g,
            protein_g_per_100g=entry.protein_g_per_100g,
            carbs_g_per_100g=entry.carbs_g_per_100g,
            fat_g_per_100g=entry.fat_g_per_100g,
            attribution="Panza local seed",
            source_url=None,
            raw_payload={
                "aliases": entry.aliases,
                "note": "Seeded regional fallback until INS/CENAN tables are imported.",
            },
        )

    def _provider_queries(self, *, name: str, category: str | None) -> list[str]:
        queries = [name]
        queries.extend(CATEGORY_PROVIDER_QUERIES.get(category or "", ()))
        normalized_seen: set[str] = set()
        unique_queries = []
        for query in queries:
            normalized = normalize_food_text(query)
            if normalized and normalized not in normalized_seen:
                normalized_seen.add(normalized)
                unique_queries.append(query)
        return unique_queries

    def _best_candidate(
        self,
        candidates: list[NutritionCandidate],
        *,
        name: str,
        category: str | None,
    ) -> NutritionCandidate | None:
        if not candidates:
            return None
        return max(
            candidates,
            key=lambda candidate: self._candidate_score(candidate, name=name, category=category),
        )

    def _is_relevant_candidate(
        self,
        candidate: NutritionCandidate,
        *,
        name: str,
        category: str | None,
    ) -> bool:
        if category == "guinea_pig":
            candidate_text = self._candidate_text(candidate)
            return any(
                alias in candidate_text
                for alias in ("cuy", "cuy chactado", "cuy frito", "cobayo", "guinea pig")
            )
        return self._candidate_score(candidate, name=name, category=category) >= 0.25

    def _candidate_score(
        self,
        candidate: NutritionCandidate,
        *,
        name: str,
        category: str | None,
    ) -> float:
        candidate_text = self._candidate_text(candidate)
        score = 0.0
        normalized_name = normalize_food_text(name)
        if normalized_name and normalized_name in candidate_text:
            score += 0.7

        aliases = self._category_aliases(category)
        for alias in aliases:
            normalized_alias = normalize_food_text(alias)
            if len(normalized_alias) >= 3 and normalized_alias in candidate_text:
                score += 0.7 if " " in normalized_alias else 0.45
                break

        terms = self._tokens(name)
        if terms:
            matched_terms = sum(1 for term in terms if term in candidate_text)
            score += 0.5 * (matched_terms / len(terms))
        return score

    def _candidate_text(self, candidate: NutritionCandidate) -> str:
        text = normalize_food_text(
            " ".join(
                value
                for value in (
                    candidate.normalized_name,
                    candidate.display_name,
                    candidate.brand_name,
                )
                if value
            )
        )
        for separator in (",", ";", ":", "/", "-", "(", ")", "[", "]"):
            text = text.replace(separator, " ")
        return " ".join(text.split())

    def _category_aliases(self, category: str | None) -> tuple[str, ...]:
        if not category:
            return ()
        for entry in NUTRITION_CATALOG:
            if entry.category == category:
                return (
                    entry.display_name,
                    *entry.aliases,
                    *CATEGORY_PROVIDER_QUERIES.get(category, ()),
                )
        return CATEGORY_PROVIDER_QUERIES.get(category, ())

    def _tokens(self, value: str) -> set[str]:
        normalized = normalize_food_text(value)
        return {
            token
            for token in normalized.replace(",", " ").split()
            if len(token) >= 3 and token not in STOPWORDS
        }

    def _usda_nutrient_value(
        self,
        nutrients: list[dict[str, Any]],
        *,
        nutrient_ids: set[int],
        require_kcal: bool = False,
    ) -> float | None:
        for nutrient in nutrients:
            nutrient_id = nutrient.get("nutrientId")
            unit_name = str(nutrient.get("unitName") or "").upper()
            if nutrient_id in nutrient_ids and (not require_kcal or unit_name == "KCAL"):
                return self._safe_float(nutrient.get("value"))
        return None

    def _safe_float(self, value: object) -> float | None:
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return None
        if parsed < 0:
            return None
        return parsed

    def _timeout(self) -> httpx.Timeout:
        return httpx.Timeout(settings.NUTRITION_PROVIDER_TIMEOUT_SECONDS)

    def macros_for_grams(
        self,
        candidate: NutritionCandidate,
        estimated_g: float,
    ) -> dict[str, float | int]:
        factor = Decimal(str(estimated_g)) / Decimal("100")
        return {
            "calories": int(round(Decimal(str(candidate.calories_per_100g)) * factor)),
            "protein_g": round(float(Decimal(str(candidate.protein_g_per_100g)) * factor), 2),
            "carbs_g": round(float(Decimal(str(candidate.carbs_g_per_100g)) * factor), 2),
            "fat_g": round(float(Decimal(str(candidate.fat_g_per_100g)) * factor), 2),
        }


nutrition_lookup_service = NutritionLookupService()
