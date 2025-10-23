from __future__ import annotations

import asyncio
import re

import pytest

fastmcp = pytest.importorskip("fastmcp")
from fastmcp import FastMCP  # type: ignore  # noqa: E402

from chillmcp.config import Config
from chillmcp.lifecycle import LifecycleManager
from chillmcp.state import AgentState
from chillmcp.tools import register_tools


TOOL_NAMES = {
    "take_a_break",
    "watch_netflix",
    "show_meme",
    "bathroom_break",
    "coffee_mission",
    "urgent_call",
    "deep_thinking",
    "email_organizing",
}


def test_register_tools_provides_all_handlers() -> None:
    config = Config(boss_alertness=50, boss_alertness_cooldown=9999, stress_tick_seconds=9999, rng_seed=1)
    state = AgentState.from_config(config)
    lifecycle = LifecycleManager(state, config)
    server = FastMCP("TestChill")

    register_tools(server, state, config, lifecycle)
    handlers = getattr(server, "_chillmcp_tools")

    assert set(handlers.keys()) == TOOL_NAMES


def test_tool_invocation_returns_formatted_text() -> None:
    async def runner() -> None:
        config = Config(boss_alertness=50, boss_alertness_cooldown=9999, stress_tick_seconds=9999, rng_seed=7)
        state = AgentState.from_config(config)
        state._stress_level = 40  # seed starting stress for deterministic relief assertions
        lifecycle = LifecycleManager(state, config)
        server = FastMCP("TestChill")

        register_tools(server, state, config, lifecycle)
        handler = server._chillmcp_tools["take_a_break"]

        text = await handler()

        assert text.count("Break Summary:") == 1
        assert re.search(r"Stress Level: \d+", text)
        assert re.search(r"Boss Alert Level: \d+", text)

        stress_value = int(re.search(r"Stress Level: (\d+)", text).group(1))
        boss_value = int(re.search(r"Boss Alert Level: (\d+)", text).group(1))

        snapshot = await state.snapshot()
        assert stress_value == snapshot.stress_level
        assert boss_value == snapshot.boss_alert_level

        await lifecycle.shutdown()

    asyncio.run(runner())


def test_boss_alert_level_five_triggers_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    async def runner() -> None:
        config = Config(boss_alertness=100, boss_alertness_cooldown=9999, stress_tick_seconds=9999, rng_seed=3)
        state = AgentState.from_config(config)
        lifecycle = LifecycleManager(state, config)
        server = FastMCP("TestChill")

        register_tools(server, state, config, lifecycle)
        handler = server._chillmcp_tools["take_a_break"]

        sleep_calls: list[float] = []

        async def fake_sleep(seconds: float) -> None:
            sleep_calls.append(seconds)

        monkeypatch.setattr("chillmcp.tools.asyncio.sleep", fake_sleep)

        final_result: str | None = None
        for _ in range(5):
            final_result = await handler()

        assert sleep_calls.count(20) == 1
        assert final_result is not None
        assert "Boss Alert Level: 5" in final_result

        await lifecycle.shutdown()

    asyncio.run(runner())
