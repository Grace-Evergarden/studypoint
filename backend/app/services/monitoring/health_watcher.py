import os

import urllib.request
import urllib.error

from app.services.monitoring.telegram_notifier import send_telegram_message


HEALTH_URL = os.getenv("HEALTH_URL") or "http://localhost:8000/api/v1/health"
FAILURE_THRESHOLD = 3


class HealthWatcher:
    """Monitors backend availability through health checks."""

    def __init__(self):
        self.consecutive_failures = 0
        self.alert_sent = False

    def check_health(self):
        """Check whether the backend is responding."""

        try:
            with urllib.request.urlopen(HEALTH_URL, timeout=5) as response:
                if response.status == 200:
                    self.consecutive_failures = 0
                    self.alert_sent = False
                    return True

        except (urllib.error.URLError, TimeoutError, OSError):
            pass

        self.consecutive_failures += 1

        return False

    def should_alert(self):
        """Return True after three consecutive failures."""

        return self.consecutive_failures >= FAILURE_THRESHOLD

    def send_health_alert(self):
        """Send a Telegram alert when the backend is unavailable."""

        if self.should_alert() and not self.alert_sent:
            send_telegram_message(
                "StudyPoint Alert: Backend is unavailable after "
                "3 consecutive failed health checks."
            )
            self.alert_sent = True
            return True

        return False


