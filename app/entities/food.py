from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.domain.enums import ConfidenceLevel
from app.entities.base import TimestampMixin, utc_now

if TYPE_CHECKING:
    from app.entities.nutrition import NutritionFoodItem
    from app.entities.user import User


class FoodLog(Base, TimestampMixin):
    __tablename__ = "food_logs"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    photo_url: Mapped[str] = mapped_column(String(500), nullable=False)
    dish_name: Mapped[str] = mapped_column(String(180), nullable=False)
    calories: Mapped[int] = mapped_column(Integer, nullable=False)
    protein_g: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0, nullable=False)
    carbs_g: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0, nullable=False)
    fat_g: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0, nullable=False)
    estimated_weight_g: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    portion_size: Mapped[str | None] = mapped_column(String(32), nullable=True)
    portion_confidence: Mapped[str | None] = mapped_column(String(32), nullable=True)
    calories_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    calories_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    confidence_level: Mapped[str] = mapped_column(
        String(32),
        default=ConfidenceLevel.MEDIUM.value,
        nullable=False,
    )
    ai_model: Mapped[str | None] = mapped_column(String(120), nullable=True)
    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    raw_ai_response: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    user: Mapped[User] = relationship(back_populates="food_logs", lazy="selectin")
    components: Mapped[list[FoodLogComponent]] = relationship(
        back_populates="food_log",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="FoodLogComponent.sort_order",
    )


class FoodLogComponent(Base, TimestampMixin):
    __tablename__ = "food_log_components"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    food_log_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("food_logs.id", ondelete="CASCADE"),
        nullable=False,
    )
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    nutrition_food_item_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("nutrition_food_items.id", ondelete="SET NULL"),
        nullable=True,
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str | None] = mapped_column(String(80), nullable=True)
    estimated_g: Mapped[Decimal | None] = mapped_column(Numeric(8, 2), nullable=True)
    calories: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    protein_g: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0, nullable=False)
    carbs_g: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0, nullable=False)
    fat_g: Mapped[Decimal] = mapped_column(Numeric(8, 2), default=0, nullable=False)
    confidence_level: Mapped[str] = mapped_column(
        String(32),
        default=ConfidenceLevel.MEDIUM.value,
        nullable=False,
    )
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    nutrition_source: Mapped[str | None] = mapped_column(String(40), nullable=True)
    nutrition_source_id: Mapped[str | None] = mapped_column(String(160), nullable=True)
    adjustment_options: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    raw_component: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    food_log: Mapped[FoodLog] = relationship(back_populates="components")
    nutrition_food_item: Mapped[NutritionFoodItem | None] = relationship(lazy="selectin")


class FoodAnalysisFeedback(Base, TimestampMixin):
    __tablename__ = "food_analysis_feedback"
    __table_args__ = {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"}

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    food_log_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("food_logs.id", ondelete="SET NULL"),
        nullable=True,
    )
    correction_text: Mapped[str] = mapped_column(Text, nullable=False)
    corrected_dish_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    original_dish_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    original_confidence_level: Mapped[str | None] = mapped_column(String(32), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="stored", nullable=False)
    learning_terms: Mapped[str | None] = mapped_column(String(500), nullable=True)
    confirmed_components: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    original_prediction: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    correction_result: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    user: Mapped[User] = relationship(lazy="selectin")
    food_log: Mapped[FoodLog | None] = relationship(lazy="selectin")


Index("ix_food_logs_user_analyzed", FoodLog.user_id, FoodLog.analyzed_at)
Index("ix_food_logs_dish_name", FoodLog.dish_name)
Index("ix_food_log_components_log_sort", FoodLogComponent.food_log_id, FoodLogComponent.sort_order)
Index("ix_food_log_components_nutrition_item", FoodLogComponent.nutrition_food_item_id)
Index("ix_food_analysis_feedback_log", FoodAnalysisFeedback.food_log_id)
Index(
    "ix_food_analysis_feedback_user_created",
    FoodAnalysisFeedback.user_id,
    FoodAnalysisFeedback.created_at,
)
Index(
    "ix_food_analysis_feedback_status_created",
    FoodAnalysisFeedback.status,
    FoodAnalysisFeedback.created_at,
)
