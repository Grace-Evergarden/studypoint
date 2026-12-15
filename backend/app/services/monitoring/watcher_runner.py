
import time

from app.services.monitoring.health_watcher import HealthWatcher


POLL_INTERVAL_SECONDS = 30


def run_health_watcher():
    """Continuously monitor backend health independently."""

    watcher = HealthWatcher()

    print("StudyPoint health watcher started.")

    while True:
        is_healthy = watcher.check_health()

        if is_healthy:
            print("Backend is healthy.")
        else:
            print(
                f"Health check failed. "
                f"Consecutive failures: {watcher.consecutive_failures}"
            )

        if watcher.should_alert():
            try:
                if watcher.send_health_alert():
                    print("Telegram outage alert sent.")
            except Exception as error:
                print(f"Failed to send Telegram alert: {error}")

        time.sleep(POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        run_health_watcher()
    except KeyboardInterrupt:
        print("\nStudyPoint health watcher stopped.")
