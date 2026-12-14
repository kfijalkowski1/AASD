from backend.domain.session import SessionState, SessionStateUpdate
from backend.mocks import llm_mock


def debrief(state: SessionState) -> SessionStateUpdate:
    generated_raport = {"text": llm_mock(state), "id": "debrief-123"}

    return SessionStateUpdate(
        debrief_id=generated_raport["id"], history_steps=["tutor:debrief"]
    )


def quiz(state: SessionState) -> SessionStateUpdate:
    generated_quiz = {
        "text": llm_mock(state),
        "answers": llm_mock(state),
        "id": "quiz-123",
    }

    return SessionStateUpdate(
        quiz_id=generated_quiz["id"], history_steps=["tutor:quiz"]
    )


def update_profile(state: SessionState) -> SessionStateUpdate:
    # TODO: call db

    return SessionStateUpdate(status="completed", history_steps=["tutor:update"])
