from __future__ import annotations

import pytest

from chillmcp.config import Config, parse_args


def test_parse_args_defaults() -> None:
    config = parse_args([])
    assert isinstance(config, Config)
    assert config.boss_alertness == 50
    assert config.boss_alertness_cooldown == 300
    assert config.stress_tick_seconds == 60
    assert config.rng_seed is None


def test_parse_args_valid_values() -> None:
    argv = ["--boss_alertness", "80", "--boss_alertness_cooldown", "120", "--rng-seed", "123"]
    config = parse_args(argv)

    assert config.boss_alertness == 80
    assert config.boss_alertness_cooldown == 120
    assert config.rng_seed == 123


@pytest.mark.parametrize(
    "argv",
    [
        ["--boss_alertness", "-1"],
        ["--boss_alertness", "101"],
        ["--boss_alertness_cooldown", "0"],
        ["--boss_alertness_cooldown", "-30"],
    ],
)
def test_parse_args_invalid_values(argv: list[str]) -> None:
    with pytest.raises(SystemExit):
        parse_args(argv)
