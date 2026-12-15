import logging
from typing import Annotated
from uuid import uuid4

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
)
from fastapi import status as http_status
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command
from pydantic import ValidationError

from backend.domain.session import SessionState
from backend.infrastructure.api.dependencies import get_graph, get_inflight_sessions
from backend.infrastructure.schemas import (
    RESUME_PAYLOAD_VALIDATORS,
    ResumeSessionRequest,
    ResumeSessionResponse,
    SessionStatusResponse,
    StartSessionRequest,
    StartSessionResponse,
)

logger = logging.getLogger(__name__)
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
    await graph.aupdate_state(config, initial_state.model_dump(), as_node="__start__")

    async def start() -> None:
        try:
            await graph.ainvoke(None, config=config, version="v2")
        except Exception:
            logger.exception("Failed to start session %s", execution_id)

    background_tasks.add_task(start)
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

    status = snapshot.values.get("status", "running")
    error = snapshot.values.get("error")
    next_nodes = list(snapshot.next)
    interrupt = snapshot.interrupts[0].value if snapshot.interrupts else None
    history_steps = snapshot.values.get("history_steps", [])
    return SessionStatusResponse(
        status=status,
        error=error,
        next_nodes=next_nodes,
        interrupt=interrupt,
        history_steps=history_steps,
    )


@router.post("/{execution_id}/react", status_code=http_status.HTTP_202_ACCEPTED)
async def resume_session(
    body: ResumeSessionRequest,
    execution_id: str,
    background_tasks: BackgroundTasks,
    graph: Annotated[CompiledStateGraph, Depends(get_graph)],
    inflight_sessions: Annotated[set[str], Depends(get_inflight_sessions)],
) -> ResumeSessionResponse:
    if execution_id in inflight_sessions:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
        )

    inflight_sessions.add(execution_id)
    payload_to_resume = None
    try:
        config: RunnableConfig = {"configurable": {"thread_id": execution_id}}
        snapshot = await graph.aget_state(config)

        if not snapshot.values:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND, detail="Session not found"
            )

        if not snapshot.interrupts:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
            )

        next_node = snapshot.next[0] if snapshot.next else None
        validator = RESUME_PAYLOAD_VALIDATORS.get(next_node) if next_node else None
        if validator is not None:
            try:
                validated = validator.validate_python(body.payload)
            except ValidationError as exc:
                raise HTTPException(
                    status_code=http_status.HTTP_422_UNPROCESSABLE_CONTENT,
                    detail=exc.errors(),
                ) from exc
            payload_to_resume = validator.dump_python(validated, mode="json")
        else:
            payload_to_resume = body.payload
    except Exception:
        inflight_sessions.discard(execution_id)
        raise

    async def resume() -> None:
        try:
            await graph.ainvoke(
                Command(resume=payload_to_resume), config=config, version="v2"
            )
        except Exception:
            logger.exception("Failed to resume session %s", execution_id)
        finally:
            inflight_sessions.discard(execution_id)

    background_tasks.add_task(resume)

    return ResumeSessionResponse()
