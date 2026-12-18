"""add career profile and structured extraction tables

Revision ID: 0002_career_profile
Revises: 0001_events_rem_notif
Create Date: 2026-12-11
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_career_profile"
down_revision = "0001_additive"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "normalized_skills",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("canonical_name", sa.String(120), nullable=False, unique=True),
        sa.Column("category", sa.String(80), nullable=False, server_default="technical"),
        sa.Column("aliases", sa.JSON(), nullable=True),
    )
    op.create_index("ix_normalized_skills_canonical_name", "normalized_skills", ["canonical_name"], unique=True)

    op.create_table(
        "career_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("headline", sa.String(255), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("years_of_experience", sa.Float(), server_default="0.0"),
        sa.Column("certifications", sa.JSON(), nullable=True),
        sa.Column("achievements", sa.JSON(), nullable=True),
        sa.Column("confidence_scores", sa.JSON(), nullable=True),
        sa.Column("confirmed_fields", sa.JSON(), nullable=True),
        sa.Column("source_resume_id", sa.Integer(), sa.ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_career_profiles_user_id", "career_profiles", ["user_id"], unique=True)

    op.create_table(
        "profile_versions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("profile_id", sa.Integer(), sa.ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("snapshot", sa.JSON(), nullable=False),
        sa.Column("change_reason", sa.String(255), server_default="manual_update"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_profile_versions_profile_id", "profile_versions", ["profile_id"])

    op.create_table(
        "experiences",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("profile_id", sa.Integer(), sa.ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company", sa.String(255), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("start_date", sa.String(50), nullable=True),
        sa.Column("end_date", sa.String(50), nullable=True),
        sa.Column("is_current", sa.Boolean(), server_default=sa.false()),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("highlights", sa.JSON(), nullable=True),
        sa.Column("is_user_confirmed", sa.Boolean(), server_default=sa.false()),
        sa.Column("confidence", sa.Float(), server_default="0.8"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_experiences_profile_id", "experiences", ["profile_id"])

    op.create_table(
        "educations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("profile_id", sa.Integer(), sa.ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("institution", sa.String(255), nullable=False),
        sa.Column("degree", sa.String(255), nullable=True),
        sa.Column("field_of_study", sa.String(255), nullable=True),
        sa.Column("start_date", sa.String(50), nullable=True),
        sa.Column("end_date", sa.String(50), nullable=True),
        sa.Column("gpa", sa.String(30), nullable=True),
        sa.Column("is_user_confirmed", sa.Boolean(), server_default=sa.false()),
        sa.Column("confidence", sa.Float(), server_default="0.8"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_educations_profile_id", "educations", ["profile_id"])

    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("profile_id", sa.Integer(), sa.ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("url", sa.String(512), nullable=True),
        sa.Column("technologies", sa.JSON(), nullable=True),
        sa.Column("highlights", sa.JSON(), nullable=True),
        sa.Column("is_user_confirmed", sa.Boolean(), server_default=sa.false()),
        sa.Column("confidence", sa.Float(), server_default="0.8"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_projects_profile_id", "projects", ["profile_id"])

    op.create_table(
        "profile_skills",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("profile_id", sa.Integer(), sa.ForeignKey("career_profiles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_name", sa.String(120), nullable=False),
        sa.Column("normalized_skill_id", sa.Integer(), sa.ForeignKey("normalized_skills.id", ondelete="SET NULL"), nullable=True),
        sa.Column("category", sa.String(80), nullable=False, server_default="technical"),
        sa.Column("proficiency", sa.String(50), server_default="intermediate"),
        sa.Column("is_user_confirmed", sa.Boolean(), server_default=sa.false()),
        sa.Column("confidence", sa.Float(), server_default="0.85"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_profile_skills_profile_id", "profile_skills", ["profile_id"])
    op.create_index("ix_profile_skills_skill_name", "profile_skills", ["skill_name"])


def downgrade() -> None:
    op.drop_table("profile_skills")
    op.drop_table("projects")
    op.drop_table("educations")
    op.drop_table("experiences")
    op.drop_table("profile_versions")
    op.drop_table("career_profiles")
    op.drop_table("normalized_skills")
