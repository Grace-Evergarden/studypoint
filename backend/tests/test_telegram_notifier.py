
import pytest
from unittest.mock import MagicMock, patch

from urllib.error import URLError

from app.services.monitoring.telegram_notifier import (
    send_telegram_message,
    TelegramNotificationError,
)


@patch.dict(
    "os.environ",
    {
        "TELEGRAM_BOT_TOKEN": "test-token",
        "TELEGRAM_CHAT_ID": "123456",
    },
)
@patch("app.services.monitoring.telegram_notifier.urllib.request.urlopen")
def test_successful_telegram_notification(mock_urlopen):
    mock_response = MagicMock()
    mock_response.read.return_value = b'{"ok": true}'
    mock_urlopen.return_value.__enter__.return_value = mock_response

    result = send_telegram_message("StudyPoint test notification")

    assert result is True
    mock_urlopen.assert_called_once()


@patch.dict("os.environ", {}, clear=True)
def test_missing_telegram_credentials():
    with pytest.raises(
        TelegramNotificationError,
        match="missing",
    ):
        send_telegram_message("Test message")


@patch.dict(
    "os.environ",
    {
        "TELEGRAM_BOT_TOKEN": "test-token",
        "TELEGRAM_CHAT_ID": "123456",
    },
)
@patch("app.services.monitoring.telegram_notifier.urllib.request.urlopen")
def test_telegram_connection_failure(mock_urlopen):
    mock_urlopen.side_effect = URLError("Connection failed")

    with pytest.raises(
        TelegramNotificationError,
        match="Failed to send",
    ):
        send_telegram_message("Test message")


@patch.dict(
    "os.environ",
    {
        "TELEGRAM_BOT_TOKEN": "test-token",
        "TELEGRAM_CHAT_ID": "123456",
    },
)
@patch("app.services.monitoring.telegram_notifier.urllib.request.urlopen")
def test_telegram_api_rejection(mock_urlopen):
    mock_response = MagicMock()
    mock_response.read.return_value = b'{"ok": false}'
    mock_urlopen.return_value.__enter__.return_value = mock_response

    with pytest.raises(
        TelegramNotificationError,
        match="rejected",
    ):
        send_telegram_message("Test message")