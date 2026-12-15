from typing import Any, Literal

from pydantic import BaseModel, TypeAdapter

from backend.domain.session import UserReaction


class StartSessionRequest(BaseModel):
    user_id: str


class StartSessionResponse(BaseModel):
    execution_id: str


class SessionStatusResponse(BaseModel):
    status: str
    error: str | None
    next_nodes: list[str]
    interrupt: dict[str, Any] | None
    history_steps: list[str]


class ResumeSessionRequest(BaseModel):
    payload: Any


class ResumeSessionResponse(BaseModel):
    status: Literal["accepted"] = "accepted"


RESUME_PAYLOAD_VALIDATORS: dict[str, TypeAdapter[Any]] = {
    "user_react": TypeAdapter(UserReaction),
    "user_debrief": TypeAdapter(dict[str, Any]),
    "user_quiz": TypeAdapter(str),
}
