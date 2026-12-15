from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.base import BaseStore

from backend.application.nodes import guard, judge, planner, scriptwriter, tutor, user
from backend.domain.session import SessionState


def graph_draft():
    return (
        StateGraph(SessionState)
        .add_node("planner", planner.planner)
        .add_node("judge", judge.judge)
        .add_node("scriptwriter_propose", scriptwriter.propose_action)
        .add_node("scriptwriter_correct", scriptwriter.correct_action)
        .add_node("guard", guard.validate_action)
        .add_node("tutor_quiz", tutor.quiz)
        .add_node("tutor_debrief", tutor.debrief)
        .add_node("tutor_update_profile", tutor.update_profile)
        .add_node("user_quiz", user.await_quiz_answers)
        .add_node("user_react", user.await_user_reaction)
        .add_node("user_debrief", user.await_debrief_ack)
        .add_edge(START, "planner")
        .add_edge("planner", "scriptwriter_propose")
        .add_edge("scriptwriter_propose", "guard")
        .add_edge("scriptwriter_correct", "guard")
        .add_edge("user_react", "judge")
        .add_edge("tutor_debrief", "user_debrief")
        .add_edge("user_debrief", "tutor_quiz")
        .add_edge("tutor_quiz", "user_quiz")
        .add_edge("user_quiz", "tutor_update_profile")
        .add_edge("tutor_update_profile", END)
    )


def build_session_graph(
    checkpointer: BaseCheckpointSaver, store: BaseStore | None = None
):
    if store:
        return graph_draft().compile(checkpointer=checkpointer, store=store)
    return graph_draft().compile(checkpointer=checkpointer)
