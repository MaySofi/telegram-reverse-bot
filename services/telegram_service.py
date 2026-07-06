import json
import urllib.request

from config import BOT_TOKEN, TELEGRAM_API_BASE_URL


def send_telegram_message(
    chat_id: int,
    text: str,
    reply_markup: dict | None = None,
):
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")

    url = f"{TELEGRAM_API_BASE_URL}/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    if reply_markup is not None:
        payload["reply_markup"] = reply_markup

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))

def request_phone_number(
    chat_id: int,
    text: str = (
        "Please enter your phone number or use the button below "
        "to share it automatically."
    ),
):
    return send_telegram_message(
        chat_id=chat_id,
        text=text,
        reply_markup={
            "keyboard": [
                [
                    {
                        "text": "📱 Share phone number",
                        "request_contact": True,
                    }
                ]
            ],
            "resize_keyboard": True,
            "one_time_keyboard": True,
        },
    )

def send_message_and_remove_keyboard(
    chat_id: int,
    text: str,
):
    return send_telegram_message(
        chat_id=chat_id,
        text=text,
        reply_markup={
            "remove_keyboard": True,
        },
    )