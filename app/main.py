from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.database import AsyncSessionLocal, engine, init_db
from app.core.exceptions import register_exception_handlers
from app.services.seed_service import seed_service

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.CREATE_TABLES_ON_STARTUP:
        await init_db()
        if settings.SEED_ON_STARTUP:
            async with AsyncSessionLocal() as session:
                session: AsyncSession
                await seed_service.seed_all(session)
                await session.commit()
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    default_response_class=ORJSONResponse,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": settings.APP_NAME, "environment": settings.ENVIRONMENT}


@app.get("/")
async def root() -> dict:
    return {"message": "Panza API is running.", "docs": "/docs"}
