from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import Field

from app.domain.enums import ConfidenceLevel
from app.dtos.common import DTO, PaginationMeta


class FoodLogComponentDTO(DTO):
    id: int | None = None
    name: str = Field(min_length=1, max_length=120)
    lookup_name: str | None = Field(default=None, max_length=120)
    preparation: str | None = Field(default=None, max_length=40)
    category: str | None = Field(default=None, max_length=80)
    estimated_g: float | None = Field(default=None, ge=0, le=2000)
    estimated_g_min: float | None = Field(default=None, ge=0, le=2000)
    estimated_g_max: float | None = Field(default=None, ge=0, le=2000)
    calories: int = Field(ge=0, le=5000)
    protein_g: float = Field(default=0, ge=0, le=500)
    carbs_g: float = Field(default=0, ge=0, le=800)
    fat_g: float = Field(default=0, ge=0, le=500)
    confidence_level: ConfidenceLevel = ConfidenceLevel.MEDIUM
    source: str = Field(max_length=32)
    nutrition_food_item_id: int | None = None
    nutrition_source: str | None = Field(default=None, max_length=40)
    nutrition_source_id: str | None = Field(default=None, max_length=160)
    nutrition_lookup_status: str | None = Field(default=None, max_length=32)
    nutrition_match_name: str | None = Field(default=None, max_length=180)
    nutrition_attribution: str | None = Field(default=None, max_length=255)
    nutrition_source_url: str | None = Field(default=None, max_length=500)
    visual_evidence: list[str] = Field(default_factory=list)
    reasoning: str | None = None
    alternatives: list[dict[str, Any]] = Field(default_factory=list)
    protein_type_confidence: str | None = Field(default=None, max_length=32)
    adjustment_options: list[dict[str, Any]] = Field(default_factory=list)


class FoodAnalysisResultDTO(DTO):
    food_detected: bool = True
    dish: str = Field(min_length=1, max_length=180)
    calories: int = Field(ge=0, le=5000)
    protein_g: float = Field(default=0, ge=0, le=500)
    carbs_g: float = Field(default=0, ge=0, le=800)
    fat_g: float = Field(default=0, ge=0, le=500)
    estimated_weight_g: float | None = Field(default=None, ge=0, le=5000)
    portion_size: str | None = Field(default=None, max_length=32)
    portion_confidence: ConfidenceLevel | None = None
    calories_min: int | None = Field(default=None, ge=0, le=5000)
    calories_max: int | None = Field(default=None, ge=0, le=5000)
    confidence_level: ConfidenceLevel = ConfidenceLevel.MEDIUM
    notes: str | None = None
    detected_items: list[str] = Field(default_factory=list)
    portion_assumption: str | None = None
    nutrition_warnings: list[str] = Field(default_factory=list)
    adjustment_options: list[dict[str, Any]] = Field(default_factory=list)
    components: list[FoodLogComponentDTO] = Field(default_factory=list)


class FoodLogDTO(DTO):
    id: int
    photo_url: str
    dish_name: str
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
    estimated_weight_g: float | None = None
    portion_size: str | None = None
    portion_confidence: ConfidenceLevel | None = None
    calories_min: int | None = None
    calories_max: int | None = None
    confidence_level: ConfidenceLevel
    ai_model: str | None = None
    analyzed_at: datetime
    components: list[FoodLogComponentDTO] = Field(default_factory=list)


class FoodHistoryResponseDTO(DTO):
    items: list[FoodLogDTO]
    pagination: PaginationMeta


class NutritionGoalsDTO(DTO):
    calories: int | None = None
    protein_g: float | None = None
    carbs_g: float | None = None
    fat_g: float | None = None
    bmr: float | None = None
    tdee: float | None = None


class DailyMacroProgressDTO(DTO):
    calories_pct: float | None = None
    protein_pct: float | None = None
    carbs_pct: float | None = None
    fat_pct: float | None = None
    remaining_calories: int | None = None


class DailySummaryDTO(DTO):
    date: str
    calories: int
    protein_g: float
    carbs_g: float
    fat_g: float
    entries: int
    goals_ready: bool = False
    missing_profile_fields: list[str] = Field(default_factory=list)
    goals_message: str | None = None
    goals: NutritionGoalsDTO | None = None
    progress: DailyMacroProgressDTO | None = None


class FoodAnalysisResponseDTO(DTO):
    result: FoodAnalysisResultDTO
    log: FoodLogDTO


class FoodAnalysisFeedbackCreateDTO(DTO):
    correction_text: str = Field(min_length=3, max_length=2000)


class FoodAnalysisFeedbackDTO(DTO):
    id: int
    food_log_id: int | None = None
    correction_text: str
    corrected_dish_name: str | None = None
    original_dish_name: str | None = None
    status: str
    learning_terms: str | None = None
    created_at: datetime


class FoodAnalysisFeedbackResponseDTO(DTO):
    log: FoodLogDTO
    feedback: FoodAnalysisFeedbackDTO
    message: str


class FoodComponentsResponseDTO(DTO):
    items: list[FoodLogComponentDTO]


class FoodLogUpdateDTO(DTO):
    dish_name: str | None = Field(default=None, min_length=1, max_length=180)
    calories: int | None = Field(default=None, ge=0, le=5000)
    protein_g: float | None = Field(default=None, ge=0, le=500)
    carbs_g: float | None = Field(default=None, ge=0, le=800)
    fat_g: float | None = Field(default=None, ge=0, le=500)
    confidence_level: ConfidenceLevel | None = None


class FoodLogComponentCreateDTO(DTO):
    name: str = Field(min_length=1, max_length=120)
    category: str | None = Field(default=None, max_length=80)
    estimated_g: float | None = Field(default=None, ge=0, le=2000)
    calories: int | None = Field(default=None, ge=0, le=5000)
    protein_g: float | None = Field(default=None, ge=0, le=500)
    carbs_g: float | None = Field(default=None, ge=0, le=800)
    fat_g: float | None = Field(default=None, ge=0, le=500)
    confidence_level: ConfidenceLevel = ConfidenceLevel.MEDIUM


class FoodLogComponentUpdateDTO(DTO):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    category: str | None = Field(default=None, max_length=80)
    estimated_g: float | None = Field(default=None, ge=0, le=2000)
    calories: int | None = Field(default=None, ge=0, le=5000)
    protein_g: float | None = Field(default=None, ge=0, le=500)
    carbs_g: float | None = Field(default=None, ge=0, le=800)
    fat_g: float | None = Field(default=None, ge=0, le=500)
    confidence_level: ConfidenceLevel | None = None
