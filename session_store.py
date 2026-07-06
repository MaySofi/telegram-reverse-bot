from dataclasses import dataclass


@dataclass
class UserSession:
    phone_number: str | None = None
    previous_response_id: str | None = None
    is_awaiting_phone_number: bool = False


_sessions: dict[int, UserSession] = {}


def get_user_session(user_id: int) -> UserSession:
    if user_id not in _sessions:
        _sessions[user_id] = UserSession()

    return _sessions[user_id]