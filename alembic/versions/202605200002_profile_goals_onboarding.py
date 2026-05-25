"""profile goals and onboarding

Revision ID: 202605200002
Revises: 202605200001
Create Date: 2026-05-20
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "202605200002"
down_revision: str | None = "202605200001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("user_profiles", sa.Column("activity_level", sa.String(length=32), nullable=True))
    op.add_column(
        "user_profiles",
        sa.Column("tdee", sa.Numeric(precision=8, scale=2), nullable=True),
    )
    op.add_column("user_profiles", sa.Column("daily_calorie_goal", sa.Integer(), nullable=True))
    op.add_column(
        "user_profiles",
        sa.Column("daily_protein_goal_g", sa.Numeric(precision=8, scale=2), nullable=True),
    )
    op.add_column(
        "user_profiles",
        sa.Column("daily_carbs_goal_g", sa.Numeric(precision=8, scale=2), nullable=True),
    )
    op.add_column(
        "user_profiles",
        sa.Column("daily_fat_goal_g", sa.Numeric(precision=8, scale=2), nullable=True),
    )
    op.add_column(
        "user_profiles",
        sa.Column(
            "onboarding_completed",
            sa.Boolean(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )


def downgrade() -> None:
    op.drop_column("user_profiles", "onboarding_completed")
    op.drop_column("user_profiles", "daily_fat_goal_g")
    op.drop_column("user_profiles", "daily_carbs_goal_g")
    op.drop_column("user_profiles", "daily_protein_goal_g")
    op.drop_column("user_profiles", "daily_calorie_goal")
    op.drop_column("user_profiles", "tdee")
    op.drop_column("user_profiles", "activity_level")
