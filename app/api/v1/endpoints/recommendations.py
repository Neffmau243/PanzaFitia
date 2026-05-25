from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.dtos.recommendation_dto import (
    ActivityCategoryDTO,
    RecommendationHistoryResponseDTO,
    RecommendationResponseDTO,
)
from app.entities.user import User
from app.services.recommendation_service import recommendation_service

router = APIRouter()


@router.get("", response_model=RecommendationResponseDTO)
async def daily_recommendations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecommendationResponseDTO:
    return await recommendation_service.daily_recommendations(db, current_user)


@router.post("/regenerate", response_model=RecommendationResponseDTO)
async def regenerate_recommendations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecommendationResponseDTO:
    return await recommendation_service.daily_recommendations(db, current_user, force=True)


@router.get("/history", response_model=RecommendationHistoryResponseDTO)
async def recommendation_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RecommendationHistoryResponseDTO:
    return await recommendation_service.history(db, current_user, limit=limit, offset=offset)


@router.get("/categories", response_model=list[ActivityCategoryDTO])
async def categories(db: AsyncSession = Depends(get_db)) -> list[ActivityCategoryDTO]:
    return await recommendation_service.list_categories(db)
