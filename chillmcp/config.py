"""Configuration parsing utilities for ChillMCP."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from typing import Sequence


DEFAULT_BOSS_ALERTNESS = 50
DEFAULT_BOSS_ALERTNESS_COOLDOWN = 300
DEFAULT_STRESS_TICK_SECONDS = 60


@dataclass(slots=True)
class Config:
    """Runtime configuration derived from CLI arguments."""

    boss_alertness: int = DEFAULT_BOSS_ALERTNESS
    boss_alertness_cooldown: int = DEFAULT_BOSS_ALERTNESS_COOLDOWN
    stress_tick_seconds: int = DEFAULT_STRESS_TICK_SECONDS
    rng_seed: int | None = None


def parse_args(args: Sequence[str] | None = None) -> Config:
    """Parse CLI arguments into a Config instance."""

    parser = argparse.ArgumentParser(
        prog="ChillMCP",
        description="Run the ChillMCP FastMCP server.",
    )
    parser.add_argument(
        "--boss_alertness",
        type=int,
        default=DEFAULT_BOSS_ALERTNESS,
        help="Probability (0-100) that boss alert increases after each break.",
    )
    parser.add_argument(
        "--boss_alertness_cooldown",
        type=int,
        default=DEFAULT_BOSS_ALERTNESS_COOLDOWN,
        help="Seconds between automatic boss alert decreases (must be > 0).",
    )
    parser.add_argument(
        "--stress-tick-seconds",
        type=int,
        default=DEFAULT_STRESS_TICK_SECONDS,
        dest="stress_tick_seconds",
        help=argparse.SUPPRESS,
    )
    parser.add_argument(
        "--rng-seed",
        type=int,
        default=None,
        dest="rng_seed",
        help="Optional seed for deterministic behavior (testing/debugging).",
    )

    namespace = parser.parse_args(args=args)

    if not 0 <= namespace.boss_alertness <= 100:
        parser.error("--boss_alertness must be within 0-100")
    if namespace.boss_alertness_cooldown <= 0:
        parser.error("--boss_alertness_cooldown must be a positive integer")
    if namespace.stress_tick_seconds <= 0:
        parser.error("--stress-tick-seconds must be a positive integer")

    return Config(
        boss_alertness=namespace.boss_alertness,
        boss_alertness_cooldown=namespace.boss_alertness_cooldown,
        stress_tick_seconds=namespace.stress_tick_seconds,
        rng_seed=namespace.rng_seed,
    )
