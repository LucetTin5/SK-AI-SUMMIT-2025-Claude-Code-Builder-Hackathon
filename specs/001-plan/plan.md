# Implementation Plan: ChillMCP Server

**Branch**: `001-plan` | **Date**: 2025-10-22 | **Spec**: README.md  
**Input**: Feature specification from `README.md` (ChillMCP mission brief)

## Summary

Build the `ChillMCP` FastMCP stdio server that equips eight break tools, manages stress/boss alert state, and enforces command-line tunables for alert probability and cooldown per README.md. The plan introduces structured state management, compliant MCP responses, and verification hooks to satisfy automated judging and hackathon storytelling goals.

## Technical Context

**Language/Version**: Python 3.11  
**Primary Dependencies**: fastmcp>=2.12.0, asyncio, random, dataclasses, typing  
**Storage**: In-memory state singleton (no external persistence)  
**Testing**: pytest + anyio (async support) planned for CLI/state regression  
**Target Platform**: STDIO-based MCP server invoked via `python main.py`  
**Project Type**: Single-process CLI/agent server  
**Performance Goals**: Sub-second responses except mandated 20s delay at Boss Alert Level 5; maintain reliable turnaround for automated tests  
**Constraints**: Zero stdout logging (stderr via logging module), deterministic CLI parsing, stress increments every simulated minute, Boss alert cooldown honors CLI value, responses match parsing regex  
**Scale/Scope**: Single agent session with extensible tool catalog; ensures future optional tools can plug into shared state

## Constitution Check

- NEEDS CLARIFICATION: `.specify/memory/constitution.md` is a placeholder with no enforceable principles. Flag to stakeholders to ratify guardrails; in the interim, enforce de facto standards from README/RECIPE (stderr logging, test-first mindset, simplicity).
- Gate Decision: Proceed with provisional guards above; must revisit once constitution is authored to ensure compliance.

## Project Structure

### Documentation (this feature)

```text
specs/001-plan/
├── plan.md
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output (OpenAPI schema)
└── tasks.md             # Phase 2 (future)
```

### Source Code (repository root)

```text
chillmcp/
├── __init__.py
├── config.py            # CLI parsing, defaults, validation
├── state.py             # Stress/Boss state machine, timers
├── tools.py             # Tool implementations using FastMCP decorators
├── responses.py         # Formatting helpers for MCP payload + break summaries
└── lifecycle.py         # Startup hooks, cooldown scheduler

tests/
├── test_cli.py          # CLI argument validation scenarios
├── test_state.py        # Stress/Boss transitions, cooldown timing
└── test_tools.py        # Tool invocations, response schema compliance

main.py                  # FastMCP bootstrap invoking chillmcp package
logging.conf             # (optional) structured stderr logging setup
```

**Structure Decision**: Adopt a lightweight `chillmcp` package so state, tool logic, and formatting stay modular while `main.py` remains the entrypoint required by submission rules; dedicated tests ensure CLI parity and state machine correctness.

## Complexity Tracking

> **No constitution violations requiring justification at this time.**

## Test Execution Notes

- 2025-10-22 — `python3 -m pytest` *(fails locally: ModuleNotFoundError: pytest in harness environment; install requirements before execution)*
