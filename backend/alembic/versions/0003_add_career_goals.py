"""add career goals table

Revision ID: 0003_career_goals
Revises: 0002_career_profile
Create Date: 2026-12-11
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_career_goals"
down_revision = "0002_career_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "career_goals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_title", sa.String(255), nullable=False),
        sa.Column("preferred_industries", sa.JSON(), nullable=True),
        sa.Column("preferred_locations", sa.JSON(), nullable=True),
        sa.Column("work_mode", sa.String(50), server_default="hybrid"),
        sa.Column("experience_level", sa.String(80), server_default="entry"),
        sa.Column("preferred_technologies", sa.JSON(), nullable=True),
        sa.Column("min_salary", sa.Integer(), nullable=True),
        sa.Column("max_salary", sa.Integer(), nullable=True),
        sa.Column("career_interests", sa.Text(), nullable=True),
        sa.Column("is_primary", sa.Boolean(), server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_career_goals_user_id", "career_goals", ["user_id"])


def downgrade() -> None:
    op.drop_table("career_goals")
