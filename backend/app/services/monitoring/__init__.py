import logging
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Literal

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


def emit_event(event: MonitoringEvent) -> None:
    logger.info("Backend event %s", asdict(event))


def get_event_sink() -> EventSink:
    return emit_event


def record_event(sink: EventSink, event_type, success: bool, **fields) -> None:
    event = MonitoringEvent(event_type, datetime.now(timezone.utc), success, **fields)
    try:
        sink(event)
    except Exception:
        logger.warning("Monitoring sink failed for %s", event_type)
