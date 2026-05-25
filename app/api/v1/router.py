from fastapi import APIRouter

from app.api.v1.endpoints import admin, auth, food, hydration, nutrition, profile, recommendations

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(profile.router, prefix="/profile", tags=["profile"])
api_router.include_router(food.router, prefix="/food", tags=["food"])
api_router.include_router(hydration.router, prefix="/hydration", tags=["hydration"])
api_router.include_router(nutrition.router, prefix="/nutrition", tags=["nutrition"])
api_router.include_router(
    recommendations.router,
    prefix="/recommendations",
    tags=["recommendations"],
)
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
