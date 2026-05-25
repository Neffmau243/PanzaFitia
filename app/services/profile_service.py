from decimal import ROUND_HALF_UP, Decimal

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.enums import ActivityLevel, Goal, Sex
from app.dtos.user_dto import BodyFatAnalysisDTO, UserProfileDTO, UserProfileUpdateDTO
from app.entities.user import User, UserProfile
from app.mappers.user_mapper import to_profile_dto
from app.repositories.profile_repository import profile_repository
from app.services.external.cloudinary_service import cloudinary_service
from app.services.external.groq_service import groq_service
from app.services.image_validation_service import read_valid_image


class ProfileService:
    async def get_or_create_profile(self, db: AsyncSession, user: User) -> UserProfile:
        profile = await profile_repository.get_by_user_id(db, user.id)
        if profile:
            return profile
        profile = UserProfile(user_id=user.id)
        db.add(profile)
        await db.flush()
        await db.refresh(profile)
        return profile

    async def update_profile(
        self,
        db: AsyncSession,
        user: User,
        payload: UserProfileUpdateDTO,
    ) -> UserProfileDTO:
        profile = await self.get_or_create_profile(db, user)
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(profile, field, value)
        self.apply_profile_calculations(profile)
        await db.flush()
        await db.refresh(profile)
        return to_profile_dto(profile)

    async def upload_profile_photo(
        self,
        db: AsyncSession,
        user: User,
        file: UploadFile,
    ) -> UserProfileDTO:
        profile = await self.get_or_create_profile(db, user)
        content, content_type = await read_valid_image(file)
        upload = await cloudinary_service.upload_image(
            content=content,
            filename=file.filename or "profile-photo.jpg",
            content_type=content_type,
            subfolder="profile",
        )
        profile.profile_photo_url = upload.secure_url
        await db.flush()
        await db.refresh(profile)
        return to_profile_dto(profile)

    async def analyze_body_fat(
        self,
        db: AsyncSession,
        user: User,
        file: UploadFile,
    ) -> BodyFatAnalysisDTO:
        profile = await self.get_or_create_profile(db, user)
        content, content_type = await read_valid_image(file)
        upload = await cloudinary_service.upload_image(
            content=content,
            filename=file.filename or "body-photo.jpg",
            content_type=content_type,
            subfolder="body",
        )
        ai_result = await groq_service.analyze_body_fat(
            upload.secure_url,
            profile_context=to_profile_dto(profile).model_dump(),
        )
        body_fat = self._safe_body_fat(ai_result.get("body_fat_percentage"))
        profile.body_fat_percentage = Decimal(str(body_fat))
        profile.body_photo_url = upload.secure_url
        self.apply_profile_calculations(profile)
        await db.flush()
        await db.refresh(profile)
        return BodyFatAnalysisDTO(
            body_fat_percentage=float(profile.body_fat_percentage or 0),
            confidence_level=str(ai_result.get("confidence_level", "low")),
            visual_notes=ai_result.get("visual_notes"),
            safety_note=ai_result.get("safety_note"),
            body_photo_url=upload.secure_url,
            profile=to_profile_dto(profile),
        )

    def apply_profile_calculations(self, profile: UserProfile) -> None:
        profile.bmr = self._calculate_bmr(profile)
        profile.tdee = self._calculate_tdee(profile)
        self._calculate_daily_goals(profile)
        profile.daily_water_goal_ml = self._calculate_daily_water_goal_ml(profile)
        profile.onboarding_completed = self._is_onboarding_completed(profile)

    def _calculate_bmr(self, profile: UserProfile) -> Decimal | None:
        if not all([profile.height_cm, profile.weight_kg, profile.age]):
            return None
        height_cm = Decimal(str(profile.height_cm))
        weight_kg = Decimal(str(profile.weight_kg))
        age = Decimal(profile.age)
        sex = profile.sex or Sex.OTHER.value
        sex_adjustment = 5 if sex == Sex.MALE.value else -161 if sex == Sex.FEMALE.value else -78
        bmr = (
            Decimal("10") * weight_kg
            + Decimal("6.25") * height_cm
            - Decimal("5") * age
            + Decimal(sex_adjustment)
        )
        return bmr.quantize(Decimal("0.01"))

    def _calculate_tdee(self, profile: UserProfile) -> Decimal | None:
        if profile.bmr is None or profile.activity_level is None:
            return None
        multipliers = {
            ActivityLevel.SEDENTARY.value: Decimal("1.20"),
            ActivityLevel.LIGHTLY_ACTIVE.value: Decimal("1.375"),
            ActivityLevel.MODERATELY_ACTIVE.value: Decimal("1.55"),
            ActivityLevel.VERY_ACTIVE.value: Decimal("1.725"),
            ActivityLevel.ATHLETE.value: Decimal("1.90"),
        }
        multiplier = multipliers.get(profile.activity_level)
        if multiplier is None:
            return None
        return (profile.bmr * multiplier).quantize(Decimal("0.01"))

    def _calculate_daily_goals(self, profile: UserProfile) -> None:
        if profile.tdee is None or profile.weight_kg is None:
            profile.daily_calorie_goal = None
            profile.daily_protein_goal_g = None
            profile.daily_carbs_goal_g = None
            profile.daily_fat_goal_g = None
            return

        if profile.goal == Goal.LOSE_FAT.value:
            calorie_goal = max(profile.tdee - Decimal("500"), Decimal("1200"))
            protein_multiplier = Decimal("2.00")
        elif profile.goal == Goal.GAIN_MUSCLE.value:
            calorie_goal = profile.tdee + Decimal("300")
            protein_multiplier = Decimal("1.80")
        else:
            calorie_goal = profile.tdee
            protein_multiplier = Decimal("1.60")

        calories = int(calorie_goal.quantize(Decimal("1")))
        protein_g = (Decimal(str(profile.weight_kg)) * protein_multiplier).quantize(Decimal("0.01"))
        fat_g = ((Decimal(calories) * Decimal("0.25")) / Decimal("9")).quantize(Decimal("0.01"))
        protein_calories = protein_g * Decimal("4")
        fat_calories = fat_g * Decimal("9")
        carbs_g = max(
            (Decimal(calories) - protein_calories - fat_calories) / Decimal("4"),
            Decimal("0"),
        ).quantize(Decimal("0.01"))

        profile.daily_calorie_goal = calories
        profile.daily_protein_goal_g = protein_g
        profile.daily_carbs_goal_g = carbs_g
        profile.daily_fat_goal_g = fat_g

    def _calculate_daily_water_goal_ml(self, profile: UserProfile) -> int | None:
        if profile.weight_kg is None:
            return None

        activity_additions = {
            ActivityLevel.SEDENTARY.value: Decimal("0"),
            ActivityLevel.LIGHTLY_ACTIVE.value: Decimal("250"),
            ActivityLevel.MODERATELY_ACTIVE.value: Decimal("500"),
            ActivityLevel.VERY_ACTIVE.value: Decimal("750"),
            ActivityLevel.ATHLETE.value: Decimal("1000"),
        }
        weight_kg = Decimal(str(profile.weight_kg))
        activity_extra_ml = activity_additions.get(profile.activity_level, Decimal("0"))
        raw_goal_ml = weight_kg * Decimal("35") + activity_extra_ml
        rounded_goal_ml = (raw_goal_ml / Decimal("50")).quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        ) * Decimal("50")
        return int(min(max(rounded_goal_ml, Decimal("1200")), Decimal("6000")))

    def _is_onboarding_completed(self, profile: UserProfile) -> bool:
        return all(
            [
                profile.height_cm,
                profile.weight_kg,
                profile.age,
                profile.sex,
                profile.goal,
                profile.activity_level,
            ]
        )

    def _safe_body_fat(self, value: object) -> float:
        try:
            parsed = float(value or 0)
        except (TypeError, ValueError):
            parsed = 0
        return max(1, min(parsed, 80))

profile_service = ProfileService()
