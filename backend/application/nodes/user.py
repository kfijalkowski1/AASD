from langgraph.types import interrupt
from backend.domain.session import SessionState, SessionStateUpdate
from pydantic import BaseModel


class UserReaction(BaseModel):
    flagged: bool
    opened: bool
    clicked: bool


def await_user_reaction(state: SessionState) -> SessionStateUpdate:
    # guard -> tu -> judge
    response = interrupt(
        {
            "action": state.action_text,
            "to": state.user_id,
        }
    )

    reaction = UserReaction.model_validate(response)
    return SessionStateUpdate(
        flagged=reaction.flagged,
        opened=reaction.opened,
        clicked=reaction.clicked,
        history_steps=["user:action"],
    )


def await_debrief_ack(state: SessionState) -> SessionStateUpdate:
    # debrief -> tu -> quiz
    response = interrupt(
        {
            "debrief": state.debrief_id,
            "to": state.user_id,
        }
    )

    # TODO: check if debrief was finished?

    return SessionStateUpdate(history_steps=["user:debrief_ack"])


def await_quiz_answers(state: SessionState) -> SessionStateUpdate:
    # quiz -> tu -> update
    response = interrupt(
        {
            "quiz": state.quiz_id,
            "to": state.user_id,
        }
    )

    # TODO: compare quiz answers??

    return SessionStateUpdate(
        quiz_answers=response, history_steps=["user:quiz_answers"]
    )
