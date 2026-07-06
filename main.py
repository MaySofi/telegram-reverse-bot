import urllib.error

import requests
from fastapi import FastAPI, Request

from services.ai_service import get_ai_response
from services.student_service import get_student_data_by_phone
from services.telegram_service import (
    request_phone_number,
    send_message_and_remove_keyboard,
    send_telegram_message,
)
from session_store import UserSession, get_user_session
from student_context import build_student_context


app = FastAPI()


@app.get("/")
def health_check():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request):
    update = await request.json()

    message = update.get("message", {})
    chat_id = message.get("chat", {}).get("id")
    user_id = message.get("from", {}).get("id")

    if not chat_id or not user_id:
        return {"status": "ignored"}

    session = get_user_session(user_id)

    if session.phone_number is None:
        return handle_phone_identification(
            message=message,
            chat_id=chat_id,
            user_id=user_id,
            session=session,
        )

    text = message.get("text", "")

    if not text:
        return {"status": "ignored"}

    try:
        student_data = get_student_data_by_phone(
            session.phone_number
        )

        if student_data is None:
            session.phone_number = None
            session.previous_response_id = None
            session.is_awaiting_phone_number = True

            request_phone_number(
                chat_id,
                "I could no longer find your student record. "
                "Please provide your phone number again.",
            )

            return {"status": "student_not_found"}

        student_context = build_student_context(student_data)

        ai_response = get_ai_response(
            text=text,
            student_context=student_context,
            previous_response_id=session.previous_response_id,
        )

        telegram_response = send_telegram_message(
            chat_id,
            ai_response.text,
        )

        session.previous_response_id = ai_response.response_id

        return {
            "status": "sent",
            "received_text": text,
            "ai_response": ai_response.text,
            "response_id": ai_response.response_id,
            "telegram_response": telegram_response,
        }

    except requests.exceptions.RequestException as error:
        return {
            "status": "ai_error",
            "error_message": str(error),
        }

    except (KeyError, IndexError, TypeError, ValueError) as error:
        return {
            "status": "invalid_response",
            "error_message": str(error),
        }

    except urllib.error.HTTPError as error:
        return {
            "status": "telegram_error",
            "error_code": error.code,
            "error_message": error.read().decode("utf-8"),
        }


def handle_phone_identification(
    message: dict,
    chat_id: int,
    user_id: int,
    session: UserSession,
):
    if not session.is_awaiting_phone_number:
        request_phone_number(chat_id)
        session.is_awaiting_phone_number = True

        return {"status": "phone_number_requested"}

    phone_number = extract_phone_number(
        message=message,
        user_id=user_id,
    )

    if not phone_number:
        request_phone_number(
            chat_id,
            "Please provide a valid phone number.",
        )

        return {"status": "phone_number_required"}

    try:
        student_data = get_student_data_by_phone(phone_number)
    except ValueError:
        request_phone_number(
            chat_id,
            "That doesn't look like a valid phone number. "
            "Please try again.",
        )

        return {"status": "invalid_phone_number"}

    if student_data is None:
        request_phone_number(
            chat_id,
            "I couldn't find a student with that phone number. "
            "Please try again.",
        )

        return {"status": "student_not_found"}

    student = student_data["student"]

    session.phone_number = student["phone"]
    session.previous_response_id = None
    session.is_awaiting_phone_number = False

    send_message_and_remove_keyboard(
        chat_id,
        (
            f"Hi {student['full_name']}, your student record "
            "was found. How can I help you?"
        ),
    )

    return {
        "status": "student_identified",
        "student_id": student["student_id"],
    }


def extract_phone_number(
    message: dict,
    user_id: int,
) -> str | None:
    contact = message.get("contact")

    if contact:
        contact_user_id = contact.get("user_id")

        if (
            contact_user_id is not None
            and contact_user_id != user_id
        ):
            return None

        return contact.get("phone_number")

    return message.get("text")