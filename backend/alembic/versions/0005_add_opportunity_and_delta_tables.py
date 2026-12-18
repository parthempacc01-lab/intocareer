"""add opportunity_analyses, skill_gaps, and career_recommendations

Revision ID: 0005_opportunity_delta
Revises: 0004_job_discovery
Create Date: 2026-12-11
"""

from alembic import op
import sqlalchemy as sa

revision = "0005_opportunity_delta"
down_revision = "0004_job_discovery"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "opportunity_analyses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("job_posting_id", sa.Integer(), sa.ForeignKey("job_postings.id", ondelete="CASCADE"), nullable=True),
        sa.Column("job_title", sa.String(255), nullable=False),
        sa.Column("company_name", sa.String(255), nullable=False),
        sa.Column("overall_score", sa.Float(), nullable=False),
        sa.Column("skill_score", sa.Float(), nullable=False),
        sa.Column("experience_score", sa.Float(), nullable=False),
        sa.Column("project_score", sa.Float(), nullable=False),
        sa.Column("education_score", sa.Float(), nullable=False),
        sa.Column("location_score", sa.Float(), nullable=False),
        sa.Column("methodology", sa.Text(), nullable=False),
        sa.Column("strong_matches", sa.JSON(), nullable=True),
        sa.Column("partial_matches", sa.JSON(), nullable=True),
        sa.Column("missing_skills", sa.JSON(), nullable=True),
        sa.Column("project_evidence", sa.JSON(), nullable=True),
        sa.Column("experience_evidence", sa.JSON(), nullable=True),
        sa.Column("improvement_areas", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_opportunity_analyses_user_id", "opportunity_analyses", ["user_id"])

    op.create_table(
        "skill_gaps",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("goal_id", sa.Integer(), sa.ForeignKey("career_goals.id", ondelete="CASCADE"), nullable=True),
        sa.Column("skill_name", sa.String(120), nullable=False),
        sa.Column("priority", sa.String(30), server_default="high"),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_skill_gaps_user_id", "skill_gaps", ["user_id"])

    op.create_table(
        "career_recommendations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("goal_id", sa.Integer(), sa.ForeignKey("career_goals.id", ondelete="CASCADE"), nullable=True),
        sa.Column("category", sa.String(80), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("priority", sa.Integer(), server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_career_recommendations_user_id", "career_recommendations", ["user_id"])


def downgrade() -> None:
    op.drop_table("career_recommendations")
    op.drop_table("skill_gaps")
    op.drop_table("opportunity_analyses")
