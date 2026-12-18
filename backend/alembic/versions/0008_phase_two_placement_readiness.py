"""Phase 2 placement readiness tables."""
from alembic import op
import sqlalchemy as sa


revision = "0008_phase_two_placement_readiness"
down_revision = "0007_phase_one_career_tools"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "eligibility_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("graduation_year", sa.Integer(), nullable=True),
        sa.Column("degree", sa.String(120), server_default=""),
        sa.Column("branch", sa.String(120), server_default=""),
        sa.Column("cgpa_or_percentage", sa.Float(), nullable=True),
        sa.Column("active_backlogs", sa.Integer(), server_default="0"),
        sa.Column("preferred_locations", sa.JSON(), nullable=True),
        sa.Column("work_modes", sa.JSON(), nullable=True),
        sa.Column("experience_years", sa.Float(), server_default="0"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "skill_gap_recommendations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill", sa.String(120), nullable=False),
        sa.Column("priority", sa.String(32), server_default="high"),
        sa.Column("learning_topic", sa.String(255), server_default=""),
        sa.Column("project_suggestion", sa.Text(), server_default=""),
        sa.Column("next_step", sa.Text(), server_default=""),
        sa.Column("status", sa.String(32), server_default="planned"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "placement_prep_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(64), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("progress_percent", sa.Integer(), server_default="0"),
        sa.Column("notes", sa.Text(), server_default=""),
        sa.Column("target_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_completed", sa.Boolean(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "company_prep_plans",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company_name", sa.String(255), nullable=False),
        sa.Column("target_role", sa.String(255), nullable=False),
        sa.Column("topics", sa.JSON(), nullable=True),
        sa.Column("practice_questions", sa.JSON(), nullable=True),
        sa.Column("milestones", sa.JSON(), nullable=True),
        sa.Column("notes", sa.Text(), server_default=""),
        sa.Column("useful_links", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "application_checklist_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("job_id", sa.Integer(), sa.ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=True),
        sa.Column("category", sa.String(64), server_default="custom"),
        sa.Column("label", sa.String(255), nullable=False),
        sa.Column("is_checked", sa.Boolean(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "offer_comparisons",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company", sa.String(255), nullable=False),
        sa.Column("role", sa.String(255), nullable=False),
        sa.Column("salary_or_stipend", sa.String(128), server_default=""),
        sa.Column("location", sa.String(255), server_default=""),
        sa.Column("work_mode", sa.String(64), server_default="hybrid"),
        sa.Column("duration", sa.String(128), server_default=""),
        sa.Column("responsibilities", sa.Text(), server_default=""),
        sa.Column("benefits", sa.Text(), server_default=""),
        sa.Column("notes", sa.Text(), server_default=""),
        sa.Column("decision_status", sa.String(64), server_default="considering"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("offer_comparisons")
    op.drop_table("application_checklist_items")
    op.drop_table("company_prep_plans")
    op.drop_table("placement_prep_items")
    op.drop_table("skill_gap_recommendations")
    op.drop_table("eligibility_profiles")
