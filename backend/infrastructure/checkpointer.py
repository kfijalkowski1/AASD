from urllib.parse import urlparse

from langgraph.checkpoint.base import BaseCheckpointSaver

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver


saver_map: dict[str, type[AsyncPostgresSaver] | type[AsyncSqliteSaver]] = {
    "postgresql": AsyncPostgresSaver,
    "postgres": AsyncPostgresSaver,
    "sqlite": AsyncSqliteSaver,
}


@asynccontextmanager
async def create_checkpointer(
    database_url: str | None = None,
) -> AsyncGenerator[BaseCheckpointSaver]:
    database_url = database_url or "sqlite:///checkpoints.sqlite"

    saver = saver_map.get(urlparse(database_url).scheme, None)
    if saver is None:
        raise ValueError(
            f"Database url is not supported {database_url}. Did not find supported checkpointer"
        )

    conn_string = (
        database_url.removeprefix("sqlite:///")
        if saver is AsyncSqliteSaver
        else database_url
    )

    async with saver.from_conn_string(conn_string) as checkpointer:
        await checkpointer.setup()
        yield checkpointer
