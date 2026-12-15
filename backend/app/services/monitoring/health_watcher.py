import urllib.request
import urllib.error


HEALTH_URL = "http://localhost:8000/api/v1/health"
FAILURE_THRESHOLD = 3


class HealthWatcher:
    """Monitors backend availability through health checks."""

    def __init__(self):
        self.consecutive_failures = 0

    def check_health(self):
        """Check whether the backend is responding."""

        try:
            with urllib.request.urlopen(HEALTH_URL, timeout=5) as response:
                if response.status == 200:
                    self.consecutive_failures = 0
                    return True

        except (urllib.error.URLError, TimeoutError, OSError):
            pass

        self.consecutive_failures += 1

        return False

    def should_alert(self):
        """Return True after three consecutive failures."""

        return self.consecutive_failures >= FAILURE_THRESHOLD