"""add companies and job_postings tables

Revision ID: 0004_job_discovery
Revises: 0003_career_goals
Create Date: 2026-12-11
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_job_discovery"
down_revision = "0003_career_goals"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False, unique=True),
        sa.Column("industry", sa.String(120), nullable=True),
        sa.Column("website", sa.String(512), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("headquarters", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_companies_name", "companies", ["name"], unique=True)

    op.create_table(
        "job_postings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id", ondelete="SET NULL"), nullable=True),
        sa.Column("company_name", sa.String(255), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("work_mode", sa.String(50), server_default="hybrid"),
        sa.Column("employment_type", sa.String(80), server_default="full_time"),
        sa.Column("experience_level", sa.String(80), nullable=True),
        sa.Column("education_requirements", sa.String(255), nullable=True),
        sa.Column("salary_info", sa.String(120), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("required_skills", sa.JSON(), nullable=True),
        sa.Column("preferred_skills", sa.JSON(), nullable=True),
        sa.Column("application_url", sa.String(512), nullable=True),
        sa.Column("source_name", sa.String(120), server_default="manual"),
        sa.Column("posted_at", sa.String(80), nullable=True),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_saved", sa.Boolean(), server_default=sa.true()),
    )
    op.create_index("ix_job_postings_user_id", "job_postings", ["user_id"])


def downgrade() -> None:
    op.drop_table("job_postings")
    op.drop_table("companies")
