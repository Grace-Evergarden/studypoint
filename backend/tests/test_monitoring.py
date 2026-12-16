
from app.services.monitoring.monitor import MonitoringService


def test_record_event():
    monitor = MonitoringService()

    monitor.record_event("ai_generation", success=True, duration=2.5)

    events = monitor.get_events()

    assert len(events) == 1
    assert events[0]["event_type"] == "ai_generation"
    assert events[0]["success"] is True
    assert events[0]["duration"] == 2.5


def test_record_failed_event():
    monitor = MonitoringService()

    monitor.record_event("pdf_upload", success=False)

    events = monitor.get_events()

    assert len(events) == 1
    assert events[0]["success"] is False


def test_filter_events_by_type():
    monitor = MonitoringService()

    monitor.record_event("ai_generation", success=True)
    monitor.record_event("pdf_upload", success=False)
    monitor.record_event("ai_generation", success=False)

    ai_events = monitor.get_events("ai_generation")

    assert len(ai_events) == 2
    assert all(event["event_type"] == "ai_generation" for event in ai_events)


def test_get_all_events():
    monitor = MonitoringService()

    monitor.record_event("ai_generation")
    monitor.record_event("pdf_upload")

    events = monitor.get_events()

    assert len(events) == 2


def test_ai_error_rate_alert():
    monitor = MonitoringService()

    for _ in range(9):
        monitor.record_event("ai_generation", success=True)

    monitor.record_event("ai_generation", success=False)

    alerts = monitor.check_alerts()

    # Exactly 10% should not trigger the alert.
    assert alerts["ai_error_rate"] is False


def test_ai_error_rate_exceeds_threshold():
    monitor = MonitoringService()

    for _ in range(8):
        monitor.record_event("ai_generation", success=True)

    for _ in range(3):
        monitor.record_event("ai_generation", success=False)

    alerts = monitor.check_alerts()

    assert alerts["ai_error_rate"] is True


def test_ai_high_latency_alert():
    monitor = MonitoringService()

    monitor.record_event("ai_generation", duration=12.0)
    monitor.record_event("ai_generation", duration=14.0)

    alerts = monitor.check_alerts()

    assert alerts["ai_high_latency"] is True


def test_pdf_failure_alert():
    monitor = MonitoringService()

    for _ in range(5):
        monitor.record_event("pdf_upload", success=False)

    alerts = monitor.check_alerts()

    assert alerts["pdf_upload_failures"] is True


def test_failed_login_alert_for_same_account():
    monitor = MonitoringService()

    for _ in range(10):
        monitor.record_event(
            "login",
            success=False,
            account_id=123
        )

    alerts = monitor.check_alerts()

    assert 123 in alerts["failed_logins"]
