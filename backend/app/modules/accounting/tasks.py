from __future__ import annotations

from celery import Task, shared_task

from app.core.logging import get_logger

logger = get_logger(__name__)


@shared_task(bind=True, name="app.modules.accounting.tasks.recalculate_customer_aging")  # type: ignore[misc]
def recalculate_customer_aging(self: Task) -> None:
    """Stub — full implementation in ERP-I003-E03-S003."""
    logger.info("Recalculating customer aging (stub)", extra={"event": "customer_aging"})
