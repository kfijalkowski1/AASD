from typing import Annotated
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    BackgroundTasks,
    status as http_status,
    HTTPException,
)
from langgraph.graph.state import CompiledStateGraph
from langchain_core.runnables import RunnableConfig
from backend.infrastructure.api.dependencies import get_graph
from backend.domain.session import SessionState
from backend.infrastructure.schemas import (
    StartSessionRequest,
    StartSessionResponse,
    SessionStatusResponse,
)

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", status_code=http_status.HTTP_201_CREATED)
async def start_session(
    body: StartSessionRequest,
    background_tasks: BackgroundTasks,
    graph: Annotated[CompiledStateGraph, Depends(get_graph)],
) -> StartSessionResponse:
    execution_id = str(uuid4())
    initial_state = SessionState(execution_id=execution_id, user_id=body.user_id)
    config: RunnableConfig = {"configurable": {"thread_id": execution_id}}
    background_tasks.add_task(graph.ainvoke, initial_state, config=config)
    return StartSessionResponse(execution_id=execution_id)


@router.get("/{execution_id}")
async def get_session(
    execution_id: str, graph: Annotated[CompiledStateGraph, Depends(get_graph)]
) -> SessionStatusResponse:
    config: RunnableConfig = {"configurable": {"thread_id": execution_id}}
    snapshot = await graph.aget_state(config)
    if not snapshot.values:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND, detail="Session not found"
        )

    status = snapshot.values.get("status", 200)
    error = snapshot.values.get("error")
    next_nodes = list(snapshot.next)
    interrupts = snapshot.interrupts[0].value if snapshot.interrupts else None

    return SessionStatusResponse(
        status=status,
        error=error,
        next_nodes=next_nodes,
        interrupts=interrupts,
        history_steps=[],
    )
