from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.dtos.user_dto import BodyFatAnalysisDTO, UserProfileDTO, UserProfileUpdateDTO
from app.entities.user import User
from app.mappers.user_mapper import to_profile_dto
from app.services.profile_service import profile_service

router = APIRouter()


@router.get("", response_model=UserProfileDTO)
async def get_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserProfileDTO:
    profile = await profile_service.get_or_create_profile(db, current_user)
    return to_profile_dto(profile)


@router.put("", response_model=UserProfileDTO)
async def update_profile(
    payload: UserProfileUpdateDTO,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserProfileDTO:
    return await profile_service.update_profile(db, current_user, payload)


@router.post("/photo", response_model=UserProfileDTO)
async def upload_profile_photo(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserProfileDTO:
    return await profile_service.upload_profile_photo(db, current_user, file)


@router.post("/body-fat", response_model=BodyFatAnalysisDTO)
async def analyze_body_fat(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BodyFatAnalysisDTO:
    return await profile_service.analyze_body_fat(db, current_user, file)
