import os
from datetime import datetime, timezone
from celery import Celery

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

celery_app = Celery(
    "intocareer",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "dispatch-due-reminders-every-minute": {
            "task": "intocareer.dispatch_due_reminders",
            "schedule": 60.0,
        }
    },
)


@celery_app.task(name="intocareer.process_resume_match")
def process_resume_match_task(resume_text: str, job_description: str) -> dict:
    from app.services.nlp_engine import analyze_match
    return analyze_match(resume_text, job_description)


@celery_app.task(name="intocareer.dispatch_due_reminders")
def dispatch_due_reminders_task() -> int:
    from app.database import SessionLocal
    from app.models import Notification, Reminder

    now = datetime.now(timezone.utc)
    db = SessionLocal()
    created_count = 0
    try:
        due_reminders = (
            db.query(Reminder)
            .filter(
                Reminder.due_at <= now,
                Reminder.is_completed.is_(False),
                Reminder.is_dismissed.is_(False),
                Reminder.notified_at.is_(None),
            )
            .all()
        )
        for rem in due_reminders:
            notif = Notification(
                user_id=rem.user_id,
                reminder_id=rem.id,
                title=f"Reminder: {rem.title}",
                message=f"Scheduled ({rem.reminder_type}) due at {rem.due_at.isoformat()}",
            )
            rem.notified_at = now
            db.add(notif)
            created_count += 1
        db.commit()
    finally:
        db.close()
    return created_count
