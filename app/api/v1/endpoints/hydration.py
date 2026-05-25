from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.dtos.common import MessageResponse
from app.dtos.hydration_dto import (
    HydrationHistoryResponseDTO,
    HydrationLogCreateDTO,
    HydrationLogDTO,
    HydrationLogUpdateDTO,
    HydrationSummaryDTO,
)
from app.entities.user import User
from app.services.hydration_service import hydration_service

router = APIRouter()


@router.post("/logs", response_model=HydrationLogDTO)
async def create_hydration_log(
    payload: HydrationLogCreateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HydrationLogDTO:
    return await hydration_service.create_log(db, current_user, payload)


@router.get("/history", response_model=HydrationHistoryResponseDTO)
async def hydration_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HydrationHistoryResponseDTO:
    return await hydration_service.history(db, current_user, limit=limit, offset=offset)


@router.get("/summary/today", response_model=HydrationSummaryDTO)
async def today_hydration_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HydrationSummaryDTO:
    return await hydration_service.today_summary(db, current_user)


@router.patch("/logs/{log_id}", response_model=HydrationLogDTO)
async def update_hydration_log(
    log_id: int,
    payload: HydrationLogUpdateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HydrationLogDTO:
    return await hydration_service.update_log(db, current_user, log_id=log_id, payload=payload)


@router.delete("/logs/{log_id}", response_model=MessageResponse)
async def delete_hydration_log(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    return await hydration_service.delete_log(db, current_user, log_id=log_id)
