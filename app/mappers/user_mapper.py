from app.dtos.admin_dto import AdminUserDTO
from app.dtos.user_dto import UserDTO, UserProfileDTO
from app.entities.user import User, UserProfile


def to_user_dto(user: User) -> UserDTO:
    return UserDTO.model_validate(user)


def to_profile_dto(profile: UserProfile) -> UserProfileDTO:
    return UserProfileDTO(
        id=profile.id,
        user_id=profile.user_id,
        height_cm=profile.height_cm,
        weight_kg=profile.weight_kg,
        age=profile.age,
        sex=profile.sex,
        goal=profile.goal,
        activity_level=profile.activity_level,
        body_fat_percentage=profile.body_fat_percentage,
        bmr=profile.bmr,
        tdee=profile.tdee,
        daily_calorie_goal=profile.daily_calorie_goal,
        daily_protein_goal_g=profile.daily_protein_goal_g,
        daily_carbs_goal_g=profile.daily_carbs_goal_g,
        daily_fat_goal_g=profile.daily_fat_goal_g,
        daily_water_goal_ml=profile.daily_water_goal_ml,
        onboarding_completed=profile.onboarding_completed,
        missing_onboarding_fields=missing_onboarding_fields(profile),
        profile_photo_url=profile.profile_photo_url,
        body_photo_url=profile.body_photo_url,
        updated_at=profile.updated_at,
    )


def missing_onboarding_fields(profile: UserProfile) -> list[str]:
    required = {
        "height_cm": profile.height_cm,
        "weight_kg": profile.weight_kg,
        "age": profile.age,
        "sex": profile.sex,
        "goal": profile.goal,
        "activity_level": profile.activity_level,
    }
    return [field for field, value in required.items() if value in (None, "")]


def to_admin_user_dto(user: User) -> AdminUserDTO:
    return AdminUserDTO(
        user=to_user_dto(user),
        profile=to_profile_dto(user.profile) if user.profile else None,
    )
