from datetime import datetime
from typing import Any

from pydantic import Field

from app.dtos.common import DTO


class NutritionFoodItemDTO(DTO):
    id: int | None = None
    source: str
    source_id: str
    normalized_name: str
    display_name: str
    category: str | None = None
    brand_name: str | None = None
    calories_per_100g: float
    protein_g_per_100g: float
    carbs_g_per_100g: float
    fat_g_per_100g: float
    attribution: str | None = None
    source_url: str | None = None
    last_synced_at: datetime | None = None


class NutritionSearchResponseDTO(DTO):
    items: list[NutritionFoodItemDTO]


class NutritionProviderStatusDTO(DTO):
    providers: dict[str, Any] = Field(default_factory=dict)
