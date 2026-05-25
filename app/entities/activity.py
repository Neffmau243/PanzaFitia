from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.entities.base import TimestampMixin

if TYPE_CHECKING:
    from app.entities.user import User


class ActivityCategory(Base, TimestampMixin):
    __tablename__ = "activity_categories"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_goal: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    recommendations: Mapped[list[ActivityRecommendation]] = relationship(
        back_populates="category",
        lazy="raise",
    )


class ActivityRecommendation(Base, TimestampMixin):
    __tablename__ = "activity_recommendations"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    category_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("activity_categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    activity_name: Mapped[str] = mapped_column(String(160), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    intensity: Mapped[str | None] = mapped_column(String(40), nullable=True)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(32), nullable=False)

    user: Mapped[User] = relationship(back_populates="recommendations", lazy="selectin")
    category: Mapped[ActivityCategory | None] = relationship(
        back_populates="recommendations",
        lazy="selectin",
    )


Index("ix_activity_categories_active_sort", ActivityCategory.is_active, ActivityCategory.sort_order)
Index(
    "ix_activity_recommendations_user_created",
    ActivityRecommendation.user_id,
    ActivityRecommendation.created_at,
)
