import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal

from .monitor import monitoring_service

logger = logging.getLogger("studypoint.monitoring")


@dataclass(frozen=True)
class MonitoringEvent:
    event_type: Literal["login_failure", "pdf_upload", "ai_generation"]
    occurred_at: datetime
    success: bool
    duration_ms: float | None = None
    account_key: str | None = None
    error_code: str | None = None


EventSink = Callable[[MonitoringEvent], None]


_notifications = ThreadPoolExecutor(max_workers=1, thread_name_prefix="telegram")


def _send_alerts() -> None:
    try:
        monitoring_service.send_alert_notifications()
    except Exception:
        logger.warning("Monitoring notification failed")


def emit_event(event: MonitoringEvent) -> None:
    logger.info("Backend event %s success=%s", event.event_type, event.success)
    monitoring_service.record_event(
        "login" if event.event_type == "login_failure" else event.event_type,
        success=event.success,
        duration=(event.duration_ms or 0.0) / 1000,
        account_id=event.account_key,
    )
    _notifications.submit(_send_alerts)


def get_event_sink() -> EventSink:
    return emit_event


def record_event(sink: EventSink, event_type, success: bool, **fields) -> None:
    event = MonitoringEvent(event_type, datetime.now(timezone.utc), success, **fields)
    try:
        sink(event)
    except Exception:
        logger.warning("Monitoring sink failed for %s", event_type)
