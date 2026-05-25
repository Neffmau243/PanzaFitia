from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_admin
from app.core.database import get_db
from app.dtos.admin_dto import (
    AdminFoodLogDTO,
    AdminFoodLogsResponseDTO,
    AdminFoodLogUpdateDTO,
    AdminStatsDTO,
    AdminUserCreateDTO,
    AdminUserDTO,
    AdminUserProfileUpdateDTO,
    AdminUsersResponseDTO,
    AdminUserUpdateDTO,
)
from app.services.admin_service import admin_service

router = APIRouter(dependencies=[Depends(get_current_admin)])


@router.get("/stats", response_model=AdminStatsDTO)
async def stats(db: AsyncSession = Depends(get_db)) -> AdminStatsDTO:
    return await admin_service.stats(db)


@router.get("/users", response_model=AdminUsersResponseDTO)
async def users(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> AdminUsersResponseDTO:
    return await admin_service.users(db, limit=limit, offset=offset)


@router.post("/users", response_model=AdminUserDTO, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: AdminUserCreateDTO,
    db: AsyncSession = Depends(get_db),
) -> AdminUserDTO:
    return await admin_service.create_user(db, payload)


@router.get("/users/{user_id}", response_model=AdminUserDTO)
async def user_detail(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> AdminUserDTO:
    return await admin_service.user_detail(db, user_id=user_id)


@router.put("/users/{user_id}", response_model=AdminUserDTO)
async def update_user(
    user_id: int,
    payload: AdminUserUpdateDTO,
    db: AsyncSession = Depends(get_db),
) -> AdminUserDTO:
    return await admin_service.update_user(db, user_id=user_id, payload=payload)


@router.put("/users/{user_id}/profile", response_model=AdminUserDTO)
async def update_user_profile(
    user_id: int,
    payload: AdminUserProfileUpdateDTO,
    db: AsyncSession = Depends(get_db),
) -> AdminUserDTO:
    return await admin_service.update_user_profile(db, user_id=user_id, payload=payload)


@router.patch("/users/{user_id}/toggle-active")
async def toggle_active(
    user_id: int,
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await admin_service.toggle_user_active(db, user_id=user_id)


@router.get("/food-logs", response_model=AdminFoodLogsResponseDTO)
async def food_logs(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user_id: int | None = Query(default=None),
    start: datetime | None = Query(default=None),
    end: datetime | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> AdminFoodLogsResponseDTO:
    return await admin_service.food_logs(
        db,
        limit=limit,
        offset=offset,
        user_id=user_id,
        start=start,
        end=end,
    )


@router.patch("/food-logs/{log_id}", response_model=AdminFoodLogDTO)
async def update_food_log(
    log_id: int,
    payload: AdminFoodLogUpdateDTO,
    db: AsyncSession = Depends(get_db),
) -> AdminFoodLogDTO:
    return await admin_service.update_food_log(db, log_id=log_id, payload=payload)
