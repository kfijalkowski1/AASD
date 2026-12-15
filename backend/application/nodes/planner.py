from backend.domain.session import SessionState, SessionStateUpdate
from backend.mocks import llm_mock


def planner(state: SessionState) -> SessionStateUpdate:
    # TODO: create plan
    llm_mock(state.user_id)
    return SessionStateUpdate(plan_id="plan-123", history_steps=["planner"])
