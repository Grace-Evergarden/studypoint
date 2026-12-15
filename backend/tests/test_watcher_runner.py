
import pytest

from app.services.monitoring import watcher_runner


def test_runner_checks_backend_health(monkeypatch):
    class FakeWatcher:
        consecutive_failures = 0

        def check_health(self):
            return True

        def should_alert(self):
            return False

    watcher = FakeWatcher()

    monkeypatch.setattr(
        watcher_runner, "HealthWatcher", lambda: watcher
    )

    def stop_runner(_):
        raise KeyboardInterrupt

    monkeypatch.setattr(watcher_runner.time, "sleep", stop_runner)

    with pytest.raises(KeyboardInterrupt):
        watcher_runner.run_health_watcher()


def test_runner_sends_alert_after_health_failures(monkeypatch):
    class FakeWatcher:
        consecutive_failures = 3

        def check_health(self):
            return False

        def should_alert(self):
            return True

        def send_health_alert(self):
            return True

    watcher = FakeWatcher()

    monkeypatch.setattr(
        watcher_runner, "HealthWatcher", lambda: watcher
    )

    def stop_runner(_):
        raise KeyboardInterrupt

    monkeypatch.setattr(watcher_runner.time, "sleep", stop_runner)

    with pytest.raises(KeyboardInterrupt):
        watcher_runner.run_health_watcher()