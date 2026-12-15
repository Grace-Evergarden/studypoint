
from collections import deque
from datetime import datetime, timedelta, timezone
from threading import Lock


WINDOW_MINUTES = 5

AI_ERROR_THRESHOLD = 0.10
AI_LATENCY_THRESHOLD = 10.0
PDF_FAILURE_THRESHOLD = 5
LOGIN_FAILURE_THRESHOLD = 10


class MonitoringService:
    """Tracks backend events within a rolling time window."""

    def __init__(self):
        self.events = deque()
        self.lock = Lock()

    def record_event(
        self,
        event_type: str,
        success: bool = True,
        duration: float = 0.0,
        account_id: int = None
    ):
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

    def check_alerts(self):
        """Check monitoring thresholds and return triggered alerts."""

        alerts = {
            "ai_error_rate": False,
            "ai_high_latency": False,
            "pdf_upload_failures": False,
            "failed_logins": [],
        }

        # AI error rate and average latency
        ai_events = self.get_events("ai_generation")

        if ai_events:
            failed_ai = sum(
                1 for event in ai_events if not event["success"]
            )

            # Strictly greater than 10%
            alerts["ai_error_rate"] = (
                failed_ai * 100
                > AI_ERROR_THRESHOLD * 100 * len(ai_events)
            )

            average_latency = sum(
                event["duration"] for event in ai_events
            ) / len(ai_events)

            alerts["ai_high_latency"] = (
                average_latency > AI_LATENCY_THRESHOLD
            )

        # PDF upload failures
        pdf_events = self.get_events("pdf_upload")

        failed_uploads = sum(
            1 for event in pdf_events if not event["success"]
        )

        alerts["pdf_upload_failures"] = (
            failed_uploads >= PDF_FAILURE_THRESHOLD
        )

        # Failed logins grouped by account
        login_events = self.get_events("login")

        failed_accounts = {}

        for event in login_events:
            if not event["success"] and event["account_id"] is not None:
                account_id = event["account_id"]

                failed_accounts[account_id] = (
                    failed_accounts.get(account_id, 0) + 1
                )

        alerts["failed_logins"] = [
            account_id
            for account_id, count in failed_accounts.items()
            if count >= LOGIN_FAILURE_THRESHOLD
        ]

        return alerts


monitoring_service = MonitoringService()
