import urllib.error

import requests
from fastapi import FastAPI, Request

from services.ai_service import get_ai_response
from services.telegram_service import send_telegram_message

app = FastAPI()

@app.get("/")
def health_check():
    return {"status": "ok"}

@app.post("/webhook")
async def telegram_webhook(request: Request):
    update = await request.json()

    message = update.get("message", {})
    text = message.get("text", "")
    chat = message.get("chat", {})
    chat_id = chat.get("id")

    if not text or not chat_id:
        return {"status": "ignored"}

    try:
        ai_response = get_ai_response(text)

        telegram_response = send_telegram_message(
            chat_id,
            ai_response,
        )

        return {
            "status": "sent",
            "received_text": text,
            "ai_response": ai_response,
            "telegram_response": telegram_response,
        }

    except requests.exceptions.RequestException as error:
        return {
            "status": "ai_error",
            "error_message": str(error),
        }

    except (KeyError, IndexError, TypeError, ValueError) as error:
        return {
            "status": "invalid_ai_response",
            "error_message": str(error),
        }

    except urllib.error.HTTPError as error:
        return {
            "status": "telegram_error",
            "error_code": error.code,
            "error_message": error.read().decode("utf-8"),
        }