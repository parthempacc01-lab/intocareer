"""add phase one career-tool fields

Revision ID: 0007_phase_one
Revises: 0006_coach_agents
Create Date: 2026-12-18
"""

from alembic import op
import sqlalchemy as sa

revision = "0007_phase_one"
down_revision = "0006_coach_agents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("job_applications") as batch_op:
        batch_op.add_column(sa.Column("follow_up_date", sa.DateTime(timezone=True), nullable=True))
        batch_op.add_column(sa.Column("rejection_reason", sa.Text(), server_default="", nullable=True))
        batch_op.add_column(sa.Column("interview_rounds", sa.JSON(), nullable=True))
    with op.batch_alter_table("career_profiles") as batch_op:
        batch_op.add_column(sa.Column("graduation_year", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("degree", sa.String(255), nullable=True))
        batch_op.add_column(sa.Column("cgpa", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("active_backlogs", sa.Integer(), server_default="0", nullable=True))
    with op.batch_alter_table("job_postings") as batch_op:
        batch_op.add_column(sa.Column("deadline", sa.DateTime(timezone=True), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("job_postings") as batch_op:
        batch_op.drop_column("deadline")
    with op.batch_alter_table("career_profiles") as batch_op:
        batch_op.drop_column("active_backlogs")
        batch_op.drop_column("cgpa")
        batch_op.drop_column("degree")
        batch_op.drop_column("graduation_year")
    with op.batch_alter_table("job_applications") as batch_op:
        batch_op.drop_column("interview_rounds")
        batch_op.drop_column("rejection_reason")
        batch_op.drop_column("follow_up_date")
