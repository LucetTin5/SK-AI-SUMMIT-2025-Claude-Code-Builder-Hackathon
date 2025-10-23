from __future__ import annotations

import asyncio

from chillmcp.state import AgentState


class MockClock:
    def __init__(self) -> None:
        self._value = 0.0

    def __call__(self) -> float:
        return self._value

    def advance(self, seconds: float) -> None:
        self._value += seconds


def test_stress_increases_over_time() -> None:
    async def runner() -> None:
        clock = MockClock()
        state = AgentState(
            alert_chance=0,
            cooldown_seconds=30,
            stress_tick_seconds=5,
            time_fn=clock,
        )

        snapshot = await state.snapshot()
        assert snapshot.stress_level == 0

        clock.advance(12)
        snapshot = await state.snapshot()
        assert snapshot.stress_level == 2  # floor(12 / 5)

        clock.advance(1000)
        snapshot = await state.snapshot()
        assert snapshot.stress_level == 100

    asyncio.run(runner())


def test_boss_alert_cooldown_reduces_level() -> None:
    async def runner() -> None:
        clock = MockClock()
        state = AgentState(
            alert_chance=100,
            cooldown_seconds=10,
            stress_tick_seconds=60,
            time_fn=clock,
        )

        await state.apply_break(relief_range=(0, 0))
        await state.apply_break(relief_range=(0, 0))
        snapshot = await state.snapshot()
        assert snapshot.boss_alert_level == 2

        clock.advance(10)
        snapshot = await state.snapshot()
        assert snapshot.boss_alert_level == 1

        clock.advance(10)
        snapshot = await state.snapshot()
        assert snapshot.boss_alert_level == 0

    asyncio.run(runner())


def test_boss_alert_level_five_triggers_delay() -> None:
    async def runner() -> None:
        clock = MockClock()
        state = AgentState(
            alert_chance=100,
            cooldown_seconds=100,
            stress_tick_seconds=60,
            time_fn=clock,
        )

        outcome = None
        for _ in range(5):
            outcome = await state.apply_break(relief_range=(0, 0))

        assert outcome is not None
        assert outcome.boss_alert_level == 5
        assert outcome.delay_required is True

    asyncio.run(runner())
