"""add events reminders notifications and job fields

Revision ID: 0001_additive
Revises:
Create Date: 2026-12-10
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001_additive"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_column(table_name: str, column_name: str) -> bool:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if table_name not in inspector.get_table_names():
        return False
    return any(col["name"] == column_name for col in inspector.get_columns(table_name))


def _has_table(table_name: str) -> bool:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    return table_name in inspector.get_table_names()


def upgrade() -> None:
    if _has_table("job_applications"):
        for col_name, col_type in [
            ("employment_type", sa.String(length=64)),
            ("salary_range", sa.String(length=128)),
            ("applied_date", sa.DateTime(timezone=True)),
            ("recruiter_name", sa.String(length=255)),
            ("recruiter_email", sa.String(length=255)),
            ("next_action", sa.String(length=255)),
        ]:
            if not _has_column("job_applications", col_name):
                op.add_column("job_applications", sa.Column(col_name, col_type, nullable=True))

    if _has_table("resumes"):
        if not _has_column("resumes", "storage_key"):
            op.add_column("resumes", sa.Column("storage_key", sa.String(length=512), nullable=True))
        if not _has_column("resumes", "file_size_bytes"):
            op.add_column("resumes", sa.Column("file_size_bytes", sa.Integer(), nullable=True))

    if not _has_table("application_events"):
        op.create_table(
            "application_events",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("job_id", sa.Integer(), sa.ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("event_type", sa.String(length=50), nullable=False),
            sa.Column("from_status", sa.String(length=50), nullable=True),
            sa.Column("to_status", sa.String(length=50), nullable=True),
            sa.Column("summary", sa.String(length=512), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), index=True),
        )

    if not _has_table("reminders"):
        op.create_table(
            "reminders",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("job_id", sa.Integer(), sa.ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("title", sa.String(length=255), nullable=False),
            sa.Column("reminder_type", sa.String(length=50), nullable=True),
            sa.Column("due_at", sa.DateTime(timezone=True), nullable=False, index=True),
            sa.Column("is_completed", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("is_dismissed", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("notified_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True)),
        )

    if not _has_table("notifications"):
        op.create_table(
            "notifications",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("reminder_id", sa.Integer(), sa.ForeignKey("reminders.id", ondelete="SET NULL"), nullable=True),
            sa.Column("title", sa.String(length=255), nullable=False),
            sa.Column("message", sa.String(length=512), nullable=False),
            sa.Column("is_read", sa.Boolean(), nullable=False, server_default=sa.false(), index=True),
            sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), index=True),
        )


def downgrade() -> None:
    op.drop_table("notifications")
    op.drop_table("reminders")
    op.drop_table("application_events")
