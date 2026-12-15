from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from backend.application.graph import build_session_graph
from backend.domain.session import SessionState


def run_happy_path() -> None:
    print("=== SCENARIO 1: HAPPY PATH ===")
    graph = build_session_graph(InMemorySaver())
    config = {"configurable": {"thread_id": "exec-happy-1"}}

    initial_state = SessionState(
        execution_id="exec-happy-1",
        user_id="user-1",
    )

    result = graph.invoke(initial_state, config=config)

    # Step 1: user:react (after guard reject -> correct -> accept)
    assert "__interrupt__" in result
    print("Interrupt 1 (user:react):", result["__interrupt__"][0].value)
    result = graph.invoke(
        Command(resume={"flagged": True, "opened": True, "clicked": False}),
        config=config,
    )

    # Step 2: user:react (terminal action)
    assert "__interrupt__" in result
    print("Interrupt 2 (user:react):", result["__interrupt__"][0].value)
    result = graph.invoke(
        Command(resume={"flagged": False, "opened": True, "clicked": True}),
        config=config,
    )

    # Step 3: user:debrief
    assert "__interrupt__" in result
    print("Interrupt 3 (user:debrief):", result["__interrupt__"][0].value)
    result = graph.invoke(Command(resume={"ack": True}), config=config)

    # Step 4: user:quiz
    assert "__interrupt__" in result
    print("Interrupt 4 (user:quiz):", result["__interrupt__"][0].value)
    result = graph.invoke(Command(resume="A, B, C"), config=config)

    assert "__interrupt__" not in result
    assert result["status"] == "completed"
    assert result.get("error") is None
    print("Status:", result["status"])
    print("History:", result["history_steps"])


def run_aborted_guard_limit() -> None:
    print("\n=== SCENARIO 2: ABORTED (GUARD RETRY LIMIT) ===")
    graph = build_session_graph(InMemorySaver())
    config = {"configurable": {"thread_id": "exec-abort-1"}}

    initial_state = SessionState(
        execution_id="exec-abort-1",
        user_id="user-2",
        action_retry_limit=1,
    )

    result = graph.invoke(initial_state, config=config)

    assert "__interrupt__" not in result
    assert result["status"] == "aborted"
    assert result["error"] == "action retry limit exceeded"
    print("Status:", result["status"])
    print("Error:", result["error"])
    print("History:", result["history_steps"])


if __name__ == "__main__":
    run_happy_path()
    run_aborted_guard_limit()
    print("\nALL SCENARIOS PASSED")
