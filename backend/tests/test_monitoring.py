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
