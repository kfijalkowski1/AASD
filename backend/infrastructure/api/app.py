# backend/infrastructure/api/app.py (instancja FastAPI, lifespan, podpięcie routerów)
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.application.graph import build_session_graph
from backend.infrastructure.checkpointer import create_checkpointer
from backend.infrastructure.api.sessions import router as sessions_router
from backend.infrastructure.api.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with create_checkpointer() as checkpointer:
        app.state.graph = build_session_graph(checkpointer)
        yield


app = FastAPI(lifespan=lifespan)

app.include_router(sessions_router)
app.include_router(health_router)
