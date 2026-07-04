import json
import os
import urllib.request
import urllib.error

from dotenv import load_dotenv
from fastapi import FastAPI, Request

load_dotenv()

app = FastAPI()

BOT_TOKEN = os.getenv("BOT_TOKEN")

@app.get("/")
def health_check():
    return {"status": "ok"}


def send_telegram_message(chat_id: int, text: str):
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is missing")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request) as response:
        return json.loads(response.read().decode("utf-8"))


@app.post("/webhook")
async def telegram_webhook(request: Request):
    update = await request.json()

    message = update.get("message", {})
    text = message.get("text", "")
    chat = message.get("chat", {})
    chat_id = chat.get("id")

    if not text or not chat_id:
        return {"status": "ignored"}

    reversed_text = text[::-1]

    try:
        telegram_response = send_telegram_message(chat_id, reversed_text)

        return {
            "status": "sent",
            "received_text": text,
            "reversed_text": reversed_text,
            "telegram_response": telegram_response,
        }

    except urllib.error.HTTPError as error:
        return {
            "status": "telegram_error",
            "error_code": error.code,
            "error_message": error.read().decode("utf-8"),
        }