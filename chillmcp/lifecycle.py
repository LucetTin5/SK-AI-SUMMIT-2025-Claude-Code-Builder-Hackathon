"""Server lifecycle helpers."""

from __future__ import annotations

import asyncio
import logging
import logging.config
from pathlib import Path
from typing import Iterable

from fastmcp import FastMCP

from .config import Config
from .state import AgentState
from .tools import register_tools

LOGGER = logging.getLogger(__name__)


def configure_logging(config_path: Path | None = None) -> None:
    """Configure logging from logging.conf if available, else fallback to basic config."""

    if config_path is None:
        config_path = Path("logging.conf")

    if config_path.exists():
        logging.config.fileConfig(config_path, disable_existing_loggers=False)
        LOGGER.debug("Loaded logging configuration from %s", config_path)
    else:
        logging.basicConfig(level=logging.INFO)
        LOGGER.debug("Fallback logging configuration applied")


class LifecycleManager:
    """Manage background tasks that keep agent state in sync."""

    def __init__(self, state: AgentState, config: Config) -> None:
        self.state = state
        self.config = config
        self._stop_event = asyncio.Event()
        self._tasks: set[asyncio.Task[None]] = set()
        self._started = False
        self._lock = asyncio.Lock()

    async def ensure_started(self) -> None:
        if self._started:
            return

        async with self._lock:
            if self._started:
                return

            loop = asyncio.get_running_loop()
            self._stop_event.clear()

            intervals = self._unique_intervals()
            for interval in intervals:
                task = loop.create_task(self._run_periodic(interval))
                task.add_done_callback(self._tasks.discard)
                self._tasks.add(task)

            self._started = True

    async def shutdown(self) -> None:
        async with self._lock:
            if not self._started:
                return

            self._stop_event.set()
            tasks = list(self._tasks)
            for task in tasks:
                task.cancel()
            for task in tasks:
                try:
                    await task
                except asyncio.CancelledError:
                    pass

            self._tasks.clear()
            self._started = False
            self._stop_event = asyncio.Event()

    def request_shutdown(self) -> None:
        self._stop_event.set()
        for task in list(self._tasks):
            task.cancel()

    def _unique_intervals(self) -> Iterable[int]:
        return {self.config.stress_tick_seconds, self.config.boss_alertness_cooldown}

    async def _run_periodic(self, interval: int) -> None:
        try:
            while not self._stop_event.is_set():
                await asyncio.sleep(interval)
                await self.state.snapshot()
        except asyncio.CancelledError:
            raise
        except Exception:  # pragma: no cover - defensive logging
            LOGGER.exception("Background synchronization task failed")


def create_server(config: Config) -> FastMCP:
    """Create and return a configured FastMCP server."""

    server = FastMCP("ChillMCP")
    state = AgentState.from_config(config)
    lifecycle = LifecycleManager(state, config)

    setattr(server, "agent_state", state)
    setattr(server, "lifecycle_manager", lifecycle)
    register_tools(server, state, config, lifecycle)

    return server
