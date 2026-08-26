from __future__ import annotations

from dataclasses import dataclass, field
from secrets import token_urlsafe


@dataclass
class UserState:
    credentials: dict | None = None
    candidates: list[dict] = field(default_factory=list)
    notice: str = ""


_states: dict[str, UserState] = {}


def get_or_create(session: dict) -> UserState:
    state_id = session.get("state_id")
    if not state_id or state_id not in _states:
        state_id = token_urlsafe(24)
        session["state_id"] = state_id
        _states[state_id] = UserState()
    return _states[state_id]


def remove(session: dict) -> None:
    state_id = session.get("state_id")
    if state_id:
        _states.pop(state_id, None)
