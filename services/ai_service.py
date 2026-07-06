from dataclasses import dataclass

import requests

from ai_prompt import build_ai_instructions
from config import (
    AI_MAX_COMPLETION_TOKENS,
    AI_REASONING_EFFORT,
    AI_REQUEST_TIMEOUT_SECONDS,
    AI_VERBOSITY,
    STUDENT_API_KEY,
    STUDENT_RESPONSES_API_URL,
)


@dataclass(frozen=True)
class AIResponse:
    text: str
    response_id: str


def get_ai_response(
    text: str,
    student_context: str,
    previous_response_id: str | None = None,
) -> AIResponse:
    if not STUDENT_API_KEY:
        raise RuntimeError(
            "STUDENT_API_KEY environment variable is missing"
        )

    headers = {
        "Authorization": f"Bearer {STUDENT_API_KEY}",
    }

    payload = {
        "instructions": build_ai_instructions(student_context),
        "input": text,
        "tools": [],
        "max_output_tokens": AI_MAX_COMPLETION_TOKENS,
        "reasoning": {
            "effort": AI_REASONING_EFFORT,
        },
        "text": {
            "verbosity": AI_VERBOSITY,
        },
    }

    if previous_response_id:
        payload["previous_response_id"] = previous_response_id

    response = requests.post(
        STUDENT_RESPONSES_API_URL,
        json=payload,
        headers=headers,
        timeout=AI_REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()

    response_data = response.json()

    if response_data.get("status") != "completed":
        raise ValueError(
            f"AI response did not complete: "
            f"{response_data.get('status')}"
        )

    response_id = response_data.get("id")

    if not isinstance(response_id, str) or not response_id:
        raise ValueError("AI response ID is missing or invalid")

    return AIResponse(
        text=_extract_output_text(response_data),
        response_id=response_id,
    )


def _extract_output_text(response_data: dict) -> str:
    output_texts = []

    for output_item in response_data.get("output", []):
        if output_item.get("type") != "message":
            continue

        for content_item in output_item.get("content", []):
            if content_item.get("type") != "output_text":
                continue

            text = content_item.get("text")

            if isinstance(text, str) and text.strip():
                output_texts.append(text.strip())

    if not output_texts:
        raise ValueError("AI response content is empty or invalid")

    return "\n".join(output_texts)