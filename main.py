import json
import os
import urllib.request
import urllib.error

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, Request

load_dotenv()

app = FastAPI()

BOT_TOKEN = os.getenv("BOT_TOKEN")
STUDENT_API_KEY = os.getenv("STUDENT_API_KEY")

STUDENT_API_URL = (
    "https://server.iac.ac.il/api/v1/studentapi/chat/completions"
)

@app.get("/")
def health_check():
    return {"status": "ok"}

def get_ai_response(text: str) -> str:
    if not STUDENT_API_KEY:
        raise RuntimeError("STUDENT_API_KEY environment variable is missing")

    headers = {
        "Authorization": f"Bearer {STUDENT_API_KEY}",
    }

    payload = {
        "messages": [
            {
                "role": "user",
                "content": text,
            }
        ],
        "max_completion_tokens": 2000,
        "reasoning_effort": "minimal",
        "verbosity": "low",
    }

    response = requests.post(
        STUDENT_API_URL,
        json=payload,
        headers=headers,
        timeout=60,
    )

    response.raise_for_status()

    response_data = response.json()

    choice = response_data["choices"][0]
    finish_reason = choice["finish_reason"]

    if finish_reason == "length":
        raise ValueError("AI response exceeded the completion token limit")

    if finish_reason != "stop":
        raise ValueError(
            f"AI response stopped unexpectedly: {finish_reason}"
        )

    content = choice["message"]["content"]

    if not isinstance(content, str) or not content.strip():
        raise ValueError("AI response content is empty or invalid")

    return content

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