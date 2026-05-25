from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.dtos.common import MessageResponse
from app.dtos.food_dto import (
    DailySummaryDTO,
    FoodAnalysisFeedbackCreateDTO,
    FoodAnalysisFeedbackResponseDTO,
    FoodAnalysisResponseDTO,
    FoodComponentsResponseDTO,
    FoodHistoryResponseDTO,
    FoodLogComponentCreateDTO,
    FoodLogComponentUpdateDTO,
    FoodLogDTO,
    FoodLogUpdateDTO,
)
from app.entities.user import User
from app.services.food_service import food_service

router = APIRouter()


@router.post("/analyze", response_model=FoodAnalysisResponseDTO)
async def analyze_food(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodAnalysisResponseDTO:
    return await food_service.analyze_food(db, current_user, file)


@router.get("/history", response_model=FoodHistoryResponseDTO)
async def food_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodHistoryResponseDTO:
    return await food_service.history(db, current_user, limit=limit, offset=offset)


@router.get("/summary/today", response_model=DailySummaryDTO)
async def today_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DailySummaryDTO:
    return await food_service.today_summary(db, current_user)


@router.get("/{log_id}", response_model=FoodLogDTO)
async def food_log_detail(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLogDTO:
    return await food_service.get_food_log(db, current_user, log_id=log_id)


@router.post("/{log_id}/feedback", response_model=FoodAnalysisFeedbackResponseDTO)
async def submit_food_feedback(
    log_id: int,
    payload: FoodAnalysisFeedbackCreateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodAnalysisFeedbackResponseDTO:
    return await food_service.submit_analysis_feedback(
        db,
        current_user,
        log_id=log_id,
        payload=payload,
    )


@router.get("/{log_id}/components", response_model=FoodComponentsResponseDTO)
async def food_components(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodComponentsResponseDTO:
    return await food_service.components(db, current_user, log_id=log_id)


@router.post("/{log_id}/components", response_model=FoodLogDTO)
async def add_food_component(
    log_id: int,
    payload: FoodLogComponentCreateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLogDTO:
    return await food_service.add_component(db, current_user, log_id=log_id, payload=payload)


@router.patch("/{log_id}/components/{component_id}", response_model=FoodLogDTO)
async def update_food_component(
    log_id: int,
    component_id: int,
    payload: FoodLogComponentUpdateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLogDTO:
    return await food_service.update_component(
        db,
        current_user,
        log_id=log_id,
        component_id=component_id,
        payload=payload,
    )


@router.delete("/{log_id}/components/{component_id}", response_model=FoodLogDTO)
async def delete_food_component(
    log_id: int,
    component_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLogDTO:
    return await food_service.delete_component(
        db,
        current_user,
        log_id=log_id,
        component_id=component_id,
    )


@router.patch("/{log_id}", response_model=FoodLogDTO)
async def update_food_log(
    log_id: int,
    payload: FoodLogUpdateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FoodLogDTO:
    return await food_service.update_food_log(db, current_user, log_id=log_id, payload=payload)


@router.delete("/{log_id}", response_model=MessageResponse)
async def delete_food_log(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    return await food_service.delete_food_log(db, current_user, log_id=log_id)
