from backend.domain.session import SessionState, SessionStateUpdate
from backend.mocks import llm_mock


def propose_action(state: SessionState) -> SessionStateUpdate:
    # TODO: based on plan, propose next action and save it to db

    llm_mock(state.plan_id, state.user_id)
    return SessionStateUpdate(
        action_id="action-123",
        action_text="test" if state.action_try == 0 else "accction",
        action_is_terminal=bool(
            state.action_id is not None and len(state.action_id) > 10
        ),
        history_steps=["scriptwriter:propose_action"],
    )


def correct_action(session: SessionState) -> SessionStateUpdate:
    # TODO: based on proposed action and guard feedback, correct action and save corrected to db
    llm_mock(session.plan_id, session.user_id)

    return SessionStateUpdate(
        action_id=f"action-123-{session.step_index}",
        action_text="corrected action",
        history_steps=["scriptwriter:correct_action"],
    )
