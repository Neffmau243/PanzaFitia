from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, ForeignKey, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.domain.enums import Goal, Sex, UserRole
from app.entities.base import TimestampMixin

if TYPE_CHECKING:
    from app.entities.activity import ActivityRecommendation
    from app.entities.food import FoodLog
    from app.entities.hydration import HydrationLog


class User(Base, TimestampMixin):
    __tablename__ = "users"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    role: Mapped[str] = mapped_column(String(32), default=UserRole.USER.value, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    profile: Mapped[UserProfile | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="selectin",
        uselist=False,
    )
    food_logs: Mapped[list[FoodLog]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="raise",
    )
    hydration_logs: Mapped[list[HydrationLog]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="raise",
    )
    recommendations: Mapped[list[ActivityRecommendation]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="raise",
    )


class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    height_cm: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    weight_kg: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    age: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sex: Mapped[str | None] = mapped_column(String(32), default=Sex.OTHER.value, nullable=True)
    goal: Mapped[str] = mapped_column(String(32), default=Goal.MAINTAIN.value, nullable=False)
    activity_level: Mapped[str | None] = mapped_column(String(32), nullable=True)
    body_fat_percentage: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    bmr: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    tdee: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    daily_calorie_goal: Mapped[int | None] = mapped_column(Integer, nullable=True)
    daily_protein_goal_g: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    daily_carbs_goal_g: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    daily_fat_goal_g: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    daily_water_goal_ml: Mapped[int | None] = mapped_column(Integer, nullable=True)
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    profile_photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    body_photo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    user: Mapped[User] = relationship(back_populates="profile", lazy="selectin")


Index("ix_users_role_active", User.role, User.is_active)
