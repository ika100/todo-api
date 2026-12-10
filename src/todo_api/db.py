"""Postgres access: connection pool, operation deadline, error mapping, schema."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import TypeVar

import psycopg
import structlog
from psycopg import AsyncConnection, waiting
from psycopg.abc import RV, PQGen
from psycopg_pool import AsyncConnectionPool, PoolTimeout

from todo_api.errors import DatabaseUnavailable

OP_DEADLINE_S = 1.0  # AC-001.17 allows 3 s; pool and connect timeouts stay within it
SCHEMA_LOCK_ID = 7_431_001_001

T = TypeVar("T")

logger = structlog.get_logger()

# Tasks abandoned after a deadline; kept so they are not garbage collected mid-flight.
_background_tasks: set[asyncio.Task[object]] = set()

_CONNECTION_ERRORS = (
    TimeoutError,
    PoolTimeout,
    psycopg.OperationalError,
    psycopg.InterfaceError,
)


def _consume(task: asyncio.Task[object]) -> None:
    _background_tasks.discard(task)
    if task.cancelled():
        return
    exc = task.exception()
    if exc is not None:
        logger.warning("database_abandoned_operation_failed", error=type(exc).__name__)


class _DeadlineMissedError(Exception):
    """The operation finished after its deadline; it was rolled back, not committed."""


class _PoolConnection(AsyncConnection):
    """Connection whose abandoned operations are dropped instead of cancelled.

    When an operation is cancelled mid-query, psycopg sends a server-side cancel request
    from the event loop and then waits for the query to end. Against a hung server this
    kept the loop busy for seconds and delayed every other request past its deadline.
    Closing the connection frees the server just as well (it aborts the query when the
    socket drops) and costs the loop nothing; the pool discards the closed connection.
    """

    async def wait(
        self,
        gen: PQGen[RV],
        interval: float = 0.1,
        timeout: float | None = None,
    ) -> RV:
        try:
            return await waiting.wait_async(
                gen, self.pgconn.socket, interval=interval, timeout=timeout
            )
        except asyncio.CancelledError:
            self.pgconn.finish()
            raise


class Database:
    """Owns the pool; every operation answers within OP_DEADLINE_S."""

    def __init__(self, url: str, schema_sql: str) -> None:
        self._schema_sql = schema_sql
        self._schema_ready = False
        self._schema_lock = asyncio.Lock()
        self._pool = AsyncConnectionPool(
            url,
            min_size=1,
            max_size=5,
            open=False,
            connection_class=_PoolConnection,
            timeout=OP_DEADLINE_S,
            kwargs={"connect_timeout": 1},
            check=AsyncConnectionPool.check_connection,
        )

    async def open(self) -> None:
        await self._pool.open(wait=False)
        try:
            await asyncio.wait_for(self.ensure_schema(), timeout=OP_DEADLINE_S)
        except Exception as exc:
            logger.warning("database_unavailable", error=type(exc).__name__)

    async def close(self) -> None:
        await self._pool.close(timeout=5)

    async def ensure_schema(self) -> None:
        async with self._schema_lock:
            if self._schema_ready:
                return
            async with self._pool.connection() as conn:
                await conn.execute("SELECT pg_advisory_xact_lock(%s)", (SCHEMA_LOCK_ID,))
                await conn.execute(self._schema_sql.encode())
            self._schema_ready = True

    async def _guarded(self, op: Callable[[AsyncConnection], Awaitable[T]], deadline: float) -> T:
        if not self._schema_ready:
            await self.ensure_schema()
        async with self._pool.connection() as conn:
            result = await op(conn)
            if asyncio.get_running_loop().time() >= deadline:
                await conn.rollback()
                raise _DeadlineMissedError
            await conn.commit()
            return result

    async def run(self, op: Callable[[AsyncConnection], Awaitable[T]]) -> T:
        deadline = asyncio.get_running_loop().time() + OP_DEADLINE_S
        task: asyncio.Task[T] = asyncio.ensure_future(self._guarded(op, deadline))
        done, _ = await asyncio.wait({task}, timeout=OP_DEADLINE_S)
        if not done:
            task.cancel()  # stop waiting on a hung server; cleanup finishes in the background
            _background_tasks.add(task)
            task.add_done_callback(_consume)
            logger.warning("database_unavailable", error="DeadlineExceeded")
            raise DatabaseUnavailable
        try:
            return task.result()
        except (*_CONNECTION_ERRORS, _DeadlineMissedError) as exc:
            logger.warning("database_unavailable", error=type(exc).__name__)
            raise DatabaseUnavailable from exc

    async def ping(self) -> None:
        async def _select_one(conn: AsyncConnection) -> None:
            await conn.execute("SELECT 1")

        await self.run(_select_one)
