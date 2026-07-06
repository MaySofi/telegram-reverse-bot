import requests

from config import (
    AI_MAX_COMPLETION_TOKENS,
    AI_REASONING_EFFORT,
    AI_REQUEST_TIMEOUT_SECONDS,
    AI_VERBOSITY,
    STUDENT_API_KEY,
    STUDENT_API_URL,
)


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
        "max_completion_tokens": AI_MAX_COMPLETION_TOKENS,
        "reasoning_effort": AI_REASONING_EFFORT,
        "verbosity": AI_VERBOSITY,
    }

    response = requests.post(
        STUDENT_API_URL,
        json=payload,
        headers=headers,
        timeout=AI_REQUEST_TIMEOUT_SECONDS,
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