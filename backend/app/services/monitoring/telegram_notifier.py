
import json
import os
import ssl
import urllib.request
import urllib.error

import certifi
from dotenv import load_dotenv


load_dotenv()


class TelegramNotificationError(Exception):
    """Raised when a Telegram notification cannot be sent."""


def send_telegram_message(message: str):
    """Send a notification to the configured Telegram chat."""

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        raise TelegramNotificationError(
            "Telegram bot token or chat ID is missing."
        )

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": message,
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    context = ssl.create_default_context(cafile=certifi.where())

    try:
        with urllib.request.urlopen(
            request,
            context=context,
            timeout=15
        ) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("ok"):
            raise TelegramNotificationError(
                "Telegram rejected the notification."
            )

        return True

    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise TelegramNotificationError(
            "Failed to send Telegram notification."
        ) from error