from typing import Literal

from langgraph.types import Command

from backend.domain.session import SessionState, SessionStateUpdate
from backend.mocks import llm_mock

JudgeTarget = Literal["tutor_debrief", "scriptwriter_propose", "__end__"]


def judge(
    state: SessionState,
) -> Command[JudgeTarget]:
    result = llm_mock(
        state.action_id,
        state.action_text,
        state.flagged,
        state.opened,
        state.clicked,
        state.last_reaction,
    )

    if state.action_is_terminal:
        # TODO: update score / save reaction?
        return Command[JudgeTarget](
            update=SessionStateUpdate(
                feedback=result,
                history_steps=["judge:final"],
                step_index=state.step_index + 1,
            ),
            goto="tutor_debrief",
        )
    next_step = state.step_index + 1
    if next_step >= state.max_steps:
        # TODO: put error message
        return Command[JudgeTarget](
            update=SessionStateUpdate(
                status="aborted",
                error="max steps exceeded",
                history_steps=["judge:abort"],
            ),
            goto="__end__",
        )

    return Command[JudgeTarget](
        update=SessionStateUpdate(
            feedback=result,
            history_steps=["judge:next_action"],
            step_index=state.step_index + 1,
        ),
        goto="scriptwriter_propose",
    )
