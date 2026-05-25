from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import JSON, BigInteger, DateTime, Index, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.entities.base import TimestampMixin


class NutritionFoodItem(Base, TimestampMixin):
    __tablename__ = "nutrition_food_items"
    __table_args__ = (
        UniqueConstraint("source", "source_id", name="uq_nutrition_food_items_source_id"),
        {"mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_0900_ai_ci"},
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    source: Mapped[str] = mapped_column(String(40), nullable=False)
    source_id: Mapped[str] = mapped_column(String(160), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(180), nullable=False)
    display_name: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str | None] = mapped_column(String(80), nullable=True)
    brand_name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    calories_per_100g: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    protein_g_per_100g: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    carbs_g_per_100g: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    fat_g_per_100g: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    attribution: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    raw_payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    last_synced_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


Index("ix_nutrition_food_items_name", NutritionFoodItem.normalized_name)
Index(
    "ix_nutrition_food_items_source_category",
    NutritionFoodItem.source,
    NutritionFoodItem.category,
)
