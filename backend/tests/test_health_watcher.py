from unittest.mock import MagicMock, patch
from urllib.error import URLError

from app.services.monitoring.health_watcher import HealthWatcher


@patch("app.services.monitoring.health_watcher.urllib.request.urlopen")
def test_successful_health_check(mock_urlopen):
    mock_response = MagicMock()
    mock_response.status = 200
    mock_urlopen.return_value.__enter__.return_value = mock_response

    watcher = HealthWatcher()

    result = watcher.check_health()

    assert result is True
    assert watcher.consecutive_failures == 0


@patch("app.services.monitoring.health_watcher.urllib.request.urlopen")
def test_failed_health_check(mock_urlopen):
    mock_urlopen.side_effect = URLError("Backend unavailable")

    watcher = HealthWatcher()

    result = watcher.check_health()

    assert result is False
    assert watcher.consecutive_failures == 1


@patch("app.services.monitoring.health_watcher.urllib.request.urlopen")
def test_alert_after_three_consecutive_failures(mock_urlopen):
    mock_urlopen.side_effect = URLError("Backend unavailable")

    watcher = HealthWatcher()

    watcher.check_health()
    watcher.check_health()

    assert watcher.should_alert() is False

    watcher.check_health()

    assert watcher.should_alert() is True


@patch("app.services.monitoring.health_watcher.urllib.request.urlopen")
def test_successful_check_resets_failure_counter(mock_urlopen):
    mock_urlopen.side_effect = [
        URLError("Backend unavailable"),
        URLError("Backend unavailable"),
    ]

    watcher = HealthWatcher()

    watcher.check_health()
    watcher.check_health()

    mock_response = MagicMock()
    mock_response.status = 200
    mock_urlopen.side_effect = None
    mock_urlopen.return_value.__enter__.return_value = mock_response

    watcher.check_health()

    assert watcher.consecutive_failures == 0
    assert watcher.should_alert() is False


@patch("app.services.monitoring.health_watcher.send_telegram_message")
def test_health_alert_sends_telegram_message(mock_send):
    watcher = HealthWatcher()
    watcher.consecutive_failures = 3

    result = watcher.send_health_alert()

    assert result is True
    mock_send.assert_called_once()
    assert "Backend is unavailable" in mock_send.call_args[0][0]


@patch("app.services.monitoring.health_watcher.send_telegram_message")
def test_health_alert_is_not_repeated(mock_send):
    watcher = HealthWatcher()
    watcher.consecutive_failures = 3

    first_result = watcher.send_health_alert()
    second_result = watcher.send_health_alert()

    assert first_result is True
    assert second_result is False
    mock_send.assert_called_once()


@patch("app.services.monitoring.health_watcher.send_telegram_message")
@patch("app.services.monitoring.health_watcher.urllib.request.urlopen")
def test_recovery_allows_new_health_alert(mock_urlopen, mock_send):
    watcher = HealthWatcher()
    watcher.consecutive_failures = 3

    watcher.send_health_alert()

    mock_response = MagicMock()
    mock_response.status = 200
    mock_urlopen.return_value.__enter__.return_value = mock_response

    watcher.check_health()

    assert watcher.consecutive_failures == 0
    assert watcher.alert_sent is False

    watcher.consecutive_failures = 3
    watcher.send_health_alert()

    assert mock_send.call_count == 2
