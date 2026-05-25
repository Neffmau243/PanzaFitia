"""food analysis feedback

Revision ID: 202605200006
Revises: 202605200005
Create Date: 2026-05-24
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202605200006"
down_revision: str | None = "202605200005"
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
        "food_analysis_feedback",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("food_log_id", sa.BigInteger(), nullable=True),
        sa.Column("correction_text", sa.Text(), nullable=False),
        sa.Column("corrected_dish_name", sa.String(length=180), nullable=True),
        sa.Column("original_dish_name", sa.String(length=180), nullable=True),
        sa.Column("original_confidence_level", sa.String(length=32), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("learning_terms", sa.String(length=500), nullable=True),
        sa.Column("confirmed_components", sa.JSON(), nullable=False),
        sa.Column("original_prediction", sa.JSON(), nullable=False),
        sa.Column("correction_result", sa.JSON(), nullable=False),
        *timestamps(),
        sa.ForeignKeyConstraint(["food_log_id"], ["food_logs.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_0900_ai_ci",
    )
    op.create_index(
        "ix_food_analysis_feedback_log",
        "food_analysis_feedback",
        ["food_log_id"],
        unique=False,
    )
    op.create_index(
        "ix_food_analysis_feedback_user_created",
        "food_analysis_feedback",
        ["user_id", "created_at"],
        unique=False,
    )
    op.create_index(
        "ix_food_analysis_feedback_status_created",
        "food_analysis_feedback",
        ["status", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_food_analysis_feedback_status_created",
        table_name="food_analysis_feedback",
    )
    op.drop_index(
        "ix_food_analysis_feedback_user_created",
        table_name="food_analysis_feedback",
    )
    op.drop_index("ix_food_analysis_feedback_log", table_name="food_analysis_feedback")
    op.drop_table("food_analysis_feedback")
