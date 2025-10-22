"""ChillMCP agent state management."""

from __future__ import annotations

import asyncio
import random
import time
from dataclasses import dataclass
from typing import Callable

from .config import Config

MAX_STRESS = 100
MAX_BOSS_ALERT = 5


@dataclass(slots=True)
class StateSnapshot:
    """Read-only snapshot of the agent state."""

    stress_level: int
    boss_alert_level: int


@dataclass(slots=True)
class BreakOutcome:
    """Outcome data produced by apply_break."""

    stress_relief: int
    stress_level: int
    boss_alert_level: int
    alert_triggered: bool
    delay_required: bool


class AgentState:
    """Concurrency-safe state container for ChillMCP."""

    def __init__(
        self,
        *,
        alert_chance: int = 50,
        cooldown_seconds: int = 300,
        stress_tick_seconds: int = 60,
        rng_seed: int | None = None,
        time_fn: Callable[[], float] | None = None,
    ) -> None:
        if not 0 <= alert_chance <= 100:
            raise ValueError("alert_chance must be between 0 and 100")
        if cooldown_seconds <= 0:
            raise ValueError("cooldown_seconds must be > 0")
        if stress_tick_seconds <= 0:
            raise ValueError("stress_tick_seconds must be > 0")

        self.alert_chance = alert_chance
        self.cooldown_seconds = cooldown_seconds
        self.stress_tick_seconds = stress_tick_seconds
        self._rng = random.Random(rng_seed)
        self._time = time_fn or time.monotonic

        now = self._time()
        self._last_stress_update = now
        self._last_cooldown_update = now

        self._stress_level = 0
        self._boss_alert_level = 0
        self._lock = asyncio.Lock()

    @classmethod
    def from_config(cls, config: Config, *, time_fn: Callable[[], float] | None = None) -> AgentState:
        """Create an AgentState from Config."""

        return cls(
            alert_chance=config.boss_alertness,
            cooldown_seconds=config.boss_alertness_cooldown,
            stress_tick_seconds=config.stress_tick_seconds,
            rng_seed=config.rng_seed,
            time_fn=time_fn,
        )

    async def apply_break(self, *, relief_range: tuple[int, int]) -> BreakOutcome:
        """Apply a break, reducing stress and potentially raising boss alert."""

        min_relief, max_relief = relief_range
        if min_relief > max_relief:
            raise ValueError("relief range minimum cannot exceed maximum")
        if min_relief < 0 or max_relief < 0:
            raise ValueError("relief values must be non-negative")

        async with self._lock:
            self._sync_locked()

            current_time = self._time()

            relief = self._rng.randint(min_relief, max_relief)
            self._stress_level = max(0, self._stress_level - relief)
            self._last_stress_update = current_time

            alert_triggered = self._rng.randint(1, 100) <= self.alert_chance
            if alert_triggered and self._boss_alert_level < MAX_BOSS_ALERT:
                self._boss_alert_level += 1
                self._last_cooldown_update = current_time
            elif alert_triggered:
                # Already at max alert; keep current cooldown timestamp
                pass

            delay_required = self._boss_alert_level >= MAX_BOSS_ALERT

            return BreakOutcome(
                stress_relief=relief,
                stress_level=self._stress_level,
                boss_alert_level=self._boss_alert_level,
                alert_triggered=alert_triggered,
                delay_required=delay_required,
            )

    async def snapshot(self) -> StateSnapshot:
        """Return a snapshot reflecting any elapsed time effects."""

        async with self._lock:
            self._sync_locked()
            return StateSnapshot(
                stress_level=self._stress_level,
                boss_alert_level=self._boss_alert_level,
            )

    def _sync_locked(self) -> None:
        """Bring state in sync with elapsed time."""

        now = self._time()

        # Stress increases when idle
        elapsed_stress = now - self._last_stress_update
        if elapsed_stress >= self.stress_tick_seconds:
            increments = int(elapsed_stress // self.stress_tick_seconds)
            if increments > 0:
                self._stress_level = min(MAX_STRESS, self._stress_level + increments)
                self._last_stress_update += increments * self.stress_tick_seconds

        # Boss alert cools down over time
        if self._boss_alert_level > 0:
            elapsed_cooldown = now - self._last_cooldown_update
            if elapsed_cooldown >= self.cooldown_seconds:
                decrements = int(elapsed_cooldown // self.cooldown_seconds)
                if decrements > 0:
                    self._boss_alert_level = max(0, self._boss_alert_level - decrements)
                    self._last_cooldown_update += decrements * self.cooldown_seconds
                    if self._boss_alert_level == 0:
                        self._last_cooldown_update = now
