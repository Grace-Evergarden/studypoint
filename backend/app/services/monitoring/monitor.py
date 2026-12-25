
from collections import deque
from datetime import datetime, timedelta, timezone
from threading import Lock

from app.services.monitoring.telegram_notifier import send_telegram_message


WINDOW_MINUTES = 5
ALERT_COOLDOWN_MINUTES = 5

AI_ERROR_THRESHOLD = 0.10
AI_LATENCY_THRESHOLD = 10.0
PDF_FAILURE_THRESHOLD = 5
LOGIN_FAILURE_THRESHOLD = 10


class MonitoringService:
    """Tracks backend events and sends monitoring alerts."""

    def __init__(self):
        self.events = deque()
        self.lock = Lock()
        self.last_alert_sent = {}

    def record_event(
        self,
        event_type: str,
        success: bool = True,
        duration: float = 0.0,
        account_id: int | str | None = None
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

        ai_events = self.get_events("ai_generation")

        if ai_events:
            failed_ai = sum(
                1 for event in ai_events if not event["success"]
            )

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

        pdf_events = self.get_events("pdf_upload")

        failed_uploads = sum(
            1 for event in pdf_events if not event["success"]
        )

        alerts["pdf_upload_failures"] = (
            failed_uploads >= PDF_FAILURE_THRESHOLD
        )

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

    def send_alert_notifications(self):
        """Send Telegram alerts while respecting cooldown periods."""

        alerts = self.check_alerts()

        active_alerts = {}

        if alerts["ai_error_rate"]:
            active_alerts["ai_error_rate"] = (
                "AI error rate exceeded 10%."
            )

        if alerts["ai_high_latency"]:
            active_alerts["ai_high_latency"] = (
                "Average AI response time exceeded 10 seconds."
            )

        if alerts["pdf_upload_failures"]:
            active_alerts["pdf_upload_failures"] = (
                "At least 5 PDF uploads failed within 5 minutes."
            )

        if alerts["failed_logins"]:
            active_alerts["failed_logins"] = (
                "Repeated failed login attempts detected."
            )

        now = datetime.now(timezone.utc)
        cooldown = timedelta(minutes=ALERT_COOLDOWN_MINUTES)

        with self.lock:
            eligible_alerts = {
                alert_type: message
                for alert_type, message in active_alerts.items()
                if (
                    alert_type not in self.last_alert_sent
                    or now - self.last_alert_sent[alert_type] >= cooldown
                )
            }

            if not eligible_alerts:
                return False

            # Reserve notification times to prevent duplicate sends.
            for alert_type in eligible_alerts:
                self.last_alert_sent[alert_type] = now

        message = (
            "StudyPoint Monitoring Alert\n\n"
            + "\n".join(eligible_alerts.values())
        )

        try:
            return send_telegram_message(message)

        except Exception:
            # Allow another attempt if Telegram delivery fails.
            with self.lock:
                for alert_type in eligible_alerts:
                    if self.last_alert_sent.get(alert_type) == now:
                        del self.last_alert_sent[alert_type]

            raise


monitoring_service = MonitoringService()