from collections import deque
from datetime import datetime, timedelta, timezone
from threading import Lock


WINDOW_MINUTES = 5


class MonitoringService:
    """Tracks backend events within a rolling time window."""

    def __init__(self):
        self.events = deque()
        self.lock = Lock()

    def record_event(self, event_type: str, success: bool = True,
                     duration: float = 0.0, account_id: int = None):
        """Record a monitoring event."""

        event = {
            "event_type": event_type,
            "success": success,
            "duration": duration,
            "account_id": account_id,
            "timestamp": datetime.now(timezone.utc),
        }

        with self.lock:
            self.events.append(event)
            self._remove_old_events()

    def _remove_old_events(self):
        """Remove events older than five minutes."""

        cutoff = datetime.now(timezone.utc) - timedelta(
            minutes=WINDOW_MINUTES
        )

        while self.events and self.events[0]["timestamp"] < cutoff:
            self.events.popleft()

    def get_events(self, event_type: str = None):
        """Return recent events, optionally filtered by type."""

        with self.lock:
            self._remove_old_events()

            if event_type is None:
                return list(self.events)

            return [
                event for event in self.events
                if event["event_type"] == event_type
            ]


monitoring_service = MonitoringService()
