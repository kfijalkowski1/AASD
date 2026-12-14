from typing import Literal

from langgraph.types import Command

from backend.domain.session import SessionState, SessionStateUpdate
from backend.mocks import llm_mock

GuardTarget = Literal["scriptwriter_correct", "user_react", "__end__"]


def validate_action(
    state: SessionState,
) -> Command[GuardTarget]:
    # TODO: validate action, return accepted, rejected + reason
    llm_mock(state.action_text)
    next_try = state.action_try + 1

    if "test" in (state.action_text or ""):
        # TODO: fail action
        if next_try >= state.action_retry_limit:
            return Command[GuardTarget](
                update=SessionStateUpdate(
                    status="aborted",
                    error="action retry limit exceeded",
                    history_steps=["guard:fail"],
                    reject_details=None,
                ),
                goto="__end__",
            )

        return Command[GuardTarget](
            update=SessionStateUpdate(
                action_try=next_try,
                history_steps=["guard:reject"],
                reject_details="bleble",
            ),
            goto="scriptwriter_correct",
        )
    # TODO: direct to USER
    return Command[GuardTarget](
        update=SessionStateUpdate(
            action_try=0, history_steps=["guard:accept"], reject_details=None
        ),
        goto="user_react",
    )
