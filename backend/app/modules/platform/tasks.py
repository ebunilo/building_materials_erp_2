from __future__ import annotations

from celery import Task, shared_task

from app.core.logging import get_logger

logger = get_logger(__name__)


@shared_task(bind=True, name="app.modules.platform.tasks.process_outbox_events")  # type: ignore[misc]
def process_outbox_events(self: Task) -> None:
    """
    Poll the outbox_events table for unpublished events and dispatch them.
    This is a stub — full implementation is part of the platform/outbox story.
    """
    logger.info("Processing outbox events (stub)", extra={"event": "outbox_poll"})
