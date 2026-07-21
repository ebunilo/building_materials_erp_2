from __future__ import annotations

from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

# ---------------------------------------------------------------------------
# Celery application
# ---------------------------------------------------------------------------
celery_app = Celery(
    "erp_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    # Retry settings for failed tasks
    task_default_retry_delay=60,
    task_max_retries=3,
)

# ---------------------------------------------------------------------------
# Celery Beat schedule (periodic tasks)
# ---------------------------------------------------------------------------
celery_app.conf.beat_schedule = {
    # Outbox event processor — runs every 10 seconds
    "process-outbox-events": {
        "task": "app.modules.platform.tasks.process_outbox_events",
        "schedule": 10.0,
    },
    # Customer aging recalculation — daily at 01:00 UTC
    "recalculate-customer-aging": {
        "task": "app.modules.accounting.tasks.recalculate_customer_aging",
        "schedule": crontab(hour=1, minute=0),
    },
    # Maintenance alert check — daily at 07:00 UTC
    "check-maintenance-alerts": {
        "task": "app.modules.maintenance.tasks.check_maintenance_alerts",
        "schedule": crontab(hour=7, minute=0),
    },
}

# ---------------------------------------------------------------------------
# Auto-discover tasks in all installed modules
# ---------------------------------------------------------------------------
celery_app.autodiscover_tasks(
    [
        "app.modules.platform",
        "app.modules.identity",
        "app.modules.accounting",
        "app.modules.notifications",
        "app.modules.maintenance",
    ]
)
