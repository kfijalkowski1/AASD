from fastapi import Request
from langgraph.graph.state import CompiledStateGraph


def get_graph(request: Request) -> CompiledStateGraph:
    return request.app.state.graph


def get_inflight_sessions(request: Request) -> set[str]:
    return request.app.state.in_flight_sessions
