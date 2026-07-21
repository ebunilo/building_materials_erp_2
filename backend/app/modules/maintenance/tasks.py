from __future__ import annotations

from celery import Task, shared_task

from app.core.logging import get_logger

logger = get_logger(__name__)


@shared_task(bind=True, name="app.modules.maintenance.tasks.check_maintenance_alerts")  # type: ignore[misc]
def check_maintenance_alerts(self: Task) -> None:
    """Stub — full implementation in ERP-I011-E04-S002."""
    logger.info("Checking maintenance alerts (stub)", extra={"event": "maintenance_alert"})
