"""food log components

Revision ID: 202605200003
Revises: 202605200002
Create Date: 2026-05-20
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202605200003"
down_revision: str | None = "202605200002"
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
    op.add_column(
        "food_logs",
        sa.Column("estimated_weight_g", sa.Numeric(precision=8, scale=2), nullable=True),
    )
    op.add_column("food_logs", sa.Column("portion_size", sa.String(length=32), nullable=True))
    op.add_column(
        "food_logs",
        sa.Column("portion_confidence", sa.String(length=32), nullable=True),
    )
    op.add_column("food_logs", sa.Column("calories_min", sa.Integer(), nullable=True))
    op.add_column("food_logs", sa.Column("calories_max", sa.Integer(), nullable=True))

    op.create_table(
        "food_log_components",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("food_log_id", sa.BigInteger(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=True),
        sa.Column("estimated_g", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("calories", sa.Integer(), nullable=False),
        sa.Column("protein_g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("carbs_g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("fat_g", sa.Numeric(precision=8, scale=2), nullable=False),
        sa.Column("confidence_level", sa.String(length=32), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
        sa.Column("adjustment_options", sa.JSON(), nullable=False),
        sa.Column("raw_component", sa.JSON(), nullable=False),
        *timestamps(),
        sa.ForeignKeyConstraint(["food_log_id"], ["food_logs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
    )
    op.create_index(
        "ix_food_log_components_log_sort",
        "food_log_components",
        ["food_log_id", "sort_order"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_food_log_components_log_sort", table_name="food_log_components")
    op.drop_table("food_log_components")
    op.drop_column("food_logs", "calories_max")
    op.drop_column("food_logs", "calories_min")
    op.drop_column("food_logs", "portion_confidence")
    op.drop_column("food_logs", "portion_size")
    op.drop_column("food_logs", "estimated_weight_g")
