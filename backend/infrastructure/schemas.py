from typing import Any

from pydantic import BaseModel


class StartSessionRequest(BaseModel):
    user_id: str


class StartSessionResponse(BaseModel):
    execution_id: str


class SessionStatusResponse(BaseModel):
    status: str
    error: str | None
    next_nodes: list[str]
    interrupts: dict[str, Any] | None
    history_steps: list[str]
