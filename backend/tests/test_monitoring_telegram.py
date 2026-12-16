from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from unittest.mock import patch

from app.services.monitoring.monitor import MonitoringService


@patch("app.services.monitoring.monitor.send_telegram_message")
def test_send_telegram_alert_for_ai_errors(mock_send):
    mock_send.return_value = True
    monitor = MonitoringService()

    for _ in range(8):
        monitor.record_event("ai_generation", success=True)

    for _ in range(3):
        monitor.record_event("ai_generation", success=False)

    result = monitor.send_alert_notifications()

    assert result is True
    mock_send.assert_called_once()

    message = mock_send.call_args[0][0]
    assert "AI error rate exceeded 10%" in message


@patch("app.services.monitoring.monitor.send_telegram_message")
def test_send_telegram_alert_for_pdf_failures(mock_send):
    mock_send.return_value = True
    monitor = MonitoringService()

    for _ in range(5):
        monitor.record_event("pdf_upload", success=False)

    result = monitor.send_alert_notifications()

    assert result is True
    mock_send.assert_called_once()

    message = mock_send.call_args[0][0]
    assert "PDF uploads failed" in message


@patch("app.services.monitoring.monitor.send_telegram_message")
def test_no_telegram_message_when_no_alerts(mock_send):
    monitor = MonitoringService()

    monitor.record_event("ai_generation", success=True, duration=2.0)

    result = monitor.send_alert_notifications()

    assert result is False
    mock_send.assert_not_called()


@patch("app.services.monitoring.monitor.send_telegram_message")
def test_multiple_alerts_in_one_telegram_message(mock_send):
    mock_send.return_value = True
    monitor = MonitoringService()

    for _ in range(8):
        monitor.record_event("ai_generation", success=True)

    for _ in range(3):
        monitor.record_event("ai_generation", success=False)

    for _ in range(5):
        monitor.record_event("pdf_upload", success=False)

    result = monitor.send_alert_notifications()

    assert result is True
    mock_send.assert_called_once()

    message = mock_send.call_args[0][0]
    assert "AI error rate exceeded 10%" in message
    assert "PDF uploads failed" in message

@patch("app.services.monitoring.monitor.send_telegram_message")
def test_alert_cooldown_prevents_duplicate_notifications(mock_send):
    mock_send.return_value = True
    monitor = MonitoringService()

    for _ in range(5):
        monitor.record_event("pdf_upload", success=False)

    first_result = monitor.send_alert_notifications()
    second_result = monitor.send_alert_notifications()

    assert first_result is True
    assert second_result is False
    assert mock_send.call_count == 1


@patch("app.services.monitoring.monitor.send_telegram_message")
def test_different_alert_types_have_independent_cooldowns(mock_send):
    mock_send.return_value = True
    monitor = MonitoringService()

    for _ in range(5):
        monitor.record_event("pdf_upload", success=False)

    monitor.send_alert_notifications()

    for _ in range(8):
        monitor.record_event("ai_generation", success=True)

    for _ in range(3):
        monitor.record_event("ai_generation", success=False)

    monitor.send_alert_notifications()

    assert mock_send.call_count == 2


@patch("app.services.monitoring.monitor.send_telegram_message")
def test_alert_can_be_sent_again_after_cooldown(mock_send):
    mock_send.return_value = True
    monitor = MonitoringService()

    for _ in range(5):
        monitor.record_event("pdf_upload", success=False)

    monitor.send_alert_notifications()

    monitor.last_alert_sent["pdf_upload_failures"] = (
        datetime.now(timezone.utc) - timedelta(minutes=6)
    )

    result = monitor.send_alert_notifications()

    assert result is True
    assert mock_send.call_count == 2
