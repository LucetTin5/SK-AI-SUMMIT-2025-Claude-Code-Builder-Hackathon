"""Formatting helpers for MCP responses."""

from __future__ import annotations


def format_response(
    headline: str,
    summary: str,
    *,
    stress_level: int,
    boss_alert_level: int,
) -> str:
    """Return a string response containing standardized summary lines."""

    return (
        f"{headline}\n\n"
        f"Break Summary: {summary}\n"
        f"Stress Level: {stress_level}\n"
        f"Boss Alert Level: {boss_alert_level}"
    )
