from operator import add
from typing import Annotated, Literal, TypedDict

from pydantic import BaseModel, Field


class SessionStateUpdate(TypedDict, total=False):
    plan_id: str
    action_id: str
    history_steps: list[str]
    status: str
    action_try: int
    reject_details: str | None
    error: str | None
    action_text: str | None
    flagged: bool | None
    opened: bool | None
    clicked: bool | None
    feedback: str | None
    quiz_answers: str | None
    last_reaction: str | None
    step_index: int
    action_is_terminal: bool
    debrief_id: str | None
    quiz_id: str | None


class SessionState(BaseModel):
    execution_id: str
    user_id: str
    plan_id: str | None = None
    action_id: str | None = None
    debrief_id: str | None = None
    quiz_id: str | None = None
    action_try: int = 0
    action_retry_limit: int = 3
    reject_details: str | None = None
    action_is_terminal: bool = False
    step_index: int = 0
    max_steps: int = 100
    status: Literal["running", "completed", "aborted"] = "running"
    error: str | None = None
    flagged: bool | None = None
    opened: bool | None = None
    clicked: bool | None = None
    feedback: str | None = None

    # TODO: to be removed once DB is set up
    last_reaction: str | None = None
    quiz_answers: str | None = None
    history_steps: Annotated[list[str], add] = Field(default_factory=list)
    action_text: str | None = None


class UserReaction(BaseModel):
    flagged: bool
    opened: bool
    clicked: bool
