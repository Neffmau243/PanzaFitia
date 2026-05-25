from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.dtos.nutrition_dto import (
    NutritionFoodItemDTO,
    NutritionProviderStatusDTO,
    NutritionSearchResponseDTO,
)
from app.entities.user import User
from app.repositories.nutrition_repository import nutrition_food_item_repository
from app.services.nutrition_lookup_service import nutrition_lookup_service

router = APIRouter()


@router.get("/providers", response_model=NutritionProviderStatusDTO)
async def nutrition_providers(
    _: User = Depends(get_current_user),
) -> NutritionProviderStatusDTO:
    return NutritionProviderStatusDTO(providers=nutrition_lookup_service.provider_status())


@router.get("/search", response_model=NutritionSearchResponseDTO)
async def search_nutrition(
    query: str = Query(..., min_length=2, max_length=120),
    category: str | None = Query(default=None, max_length=80),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> NutritionSearchResponseDTO:
    resolved = await nutrition_lookup_service.resolve_component(
        db,
        name=query,
        category=category,
    )
    if resolved is None:
        return NutritionSearchResponseDTO(items=[])

    item = await nutrition_food_item_repository.get_by_source(
        db,
        source=resolved.candidate.source,
        source_id=resolved.candidate.source_id,
    )
    if item is None:
        return NutritionSearchResponseDTO(items=[])
    return NutritionSearchResponseDTO(items=[NutritionFoodItemDTO.model_validate(item)])


@router.get("/barcode/{barcode}", response_model=NutritionFoodItemDTO)
async def nutrition_by_barcode(
    barcode: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> NutritionFoodItemDTO:
    resolved = await nutrition_lookup_service.resolve_component(
        db,
        name=barcode,
        barcode=barcode,
    )
    if resolved is None:
        return NutritionFoodItemDTO(
            source="none",
            source_id=barcode,
            normalized_name=barcode,
            display_name="Unknown product",
            calories_per_100g=0,
            protein_g_per_100g=0,
            carbs_g_per_100g=0,
            fat_g_per_100g=0,
        )
    item = await nutrition_food_item_repository.get_by_source(
        db,
        source=resolved.candidate.source,
        source_id=resolved.candidate.source_id,
    )
    if item is None:
        return NutritionFoodItemDTO(
            source=resolved.candidate.source,
            source_id=resolved.candidate.source_id,
            normalized_name=resolved.candidate.normalized_name,
            display_name=resolved.candidate.display_name,
            category=resolved.candidate.category,
            brand_name=resolved.candidate.brand_name,
            calories_per_100g=resolved.candidate.calories_per_100g,
            protein_g_per_100g=resolved.candidate.protein_g_per_100g,
            carbs_g_per_100g=resolved.candidate.carbs_g_per_100g,
            fat_g_per_100g=resolved.candidate.fat_g_per_100g,
            attribution=resolved.candidate.attribution,
            source_url=resolved.candidate.source_url,
        )
    return NutritionFoodItemDTO.model_validate(item)
