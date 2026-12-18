"""Phase 3 automation, saved searches, and company research tables."""
from alembic import op
import sqlalchemy as sa


revision = "0009_phase_three_automation_privacy"
down_revision = "0008_phase_two_placement_readiness"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "saved_searches",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("role", sa.String(255), server_default=""),
        sa.Column("location", sa.String(255), server_default=""),
        sa.Column("skills", sa.JSON(), nullable=True),
        sa.Column("work_mode", sa.String(64), server_default=""),
        sa.Column("employment_type", sa.String(64), server_default=""),
        sa.Column("email_alerts_enabled", sa.Boolean(), server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "company_research",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("company_name", sa.String(255), nullable=False),
        sa.Column("website", sa.String(512), server_default=""),
        sa.Column("industry", sa.String(120), server_default=""),
        sa.Column("location", sa.String(255), server_default=""),
        sa.Column("hiring_notes", sa.Text(), server_default=""),
        sa.Column("recruiter_notes", sa.Text(), server_default=""),
        sa.Column("interview_experience_notes", sa.Text(), server_default=""),
        sa.Column("prep_resources", sa.JSON(), nullable=True),
        sa.Column("useful_links", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("company_research")
    op.drop_table("saved_searches")
