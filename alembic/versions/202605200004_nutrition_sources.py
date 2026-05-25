"""nutrition sources

Revision ID: 202605200004
Revises: 202605200003
Create Date: 2026-05-20
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202605200004"
down_revision: str | None = "202605200003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    ]


def upgrade() -> None:
    op.create_table(
        "nutrition_food_items",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("source", sa.String(length=40), nullable=False),
        sa.Column("source_id", sa.String(length=160), nullable=False),
        sa.Column("normalized_name", sa.String(length=180), nullable=False),
        sa.Column("display_name", sa.String(length=180), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=True),
        sa.Column("brand_name", sa.String(length=160), nullable=True),
        sa.Column("calories_per_100g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("protein_g_per_100g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("carbs_g_per_100g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("fat_g_per_100g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("attribution", sa.String(length=255), nullable=True),
        sa.Column("source_url", sa.String(length=500), nullable=True),
        sa.Column("raw_payload", sa.JSON(), nullable=False),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
        *timestamps(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source", "source_id", name="uq_nutrition_food_items_source_id"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
    )
    op.create_index(
        "ix_nutrition_food_items_name",
        "nutrition_food_items",
        ["normalized_name"],
        unique=False,
    )
    op.create_index(
        "ix_nutrition_food_items_source_category",
        "nutrition_food_items",
        ["source", "category"],
        unique=False,
    )

    op.add_column(
        "food_log_components",
        sa.Column("nutrition_food_item_id", sa.BigInteger(), nullable=True),
    )
    op.add_column(
        "food_log_components",
        sa.Column("nutrition_source", sa.String(length=40), nullable=True),
    )
    op.add_column(
        "food_log_components",
        sa.Column("nutrition_source_id", sa.String(length=160), nullable=True),
    )
    op.create_foreign_key(
        "fk_food_log_components_nutrition_item",
        "food_log_components",
        "nutrition_food_items",
        ["nutrition_food_item_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        "ix_food_log_components_nutrition_item",
        "food_log_components",
        ["nutrition_food_item_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_food_log_components_nutrition_item", table_name="food_log_components")
    op.drop_constraint(
        "fk_food_log_components_nutrition_item",
        "food_log_components",
        type_="foreignkey",
    )
    op.drop_column("food_log_components", "nutrition_source_id")
    op.drop_column("food_log_components", "nutrition_source")
    op.drop_column("food_log_components", "nutrition_food_item_id")
    op.drop_index(
        "ix_nutrition_food_items_source_category",
        table_name="nutrition_food_items",
    )
    op.drop_index("ix_nutrition_food_items_name", table_name="nutrition_food_items")
    op.drop_table("nutrition_food_items")
