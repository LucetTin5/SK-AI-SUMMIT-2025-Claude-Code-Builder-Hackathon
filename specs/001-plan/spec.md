# ChillMCP Feature Specification

## Overview
Deliver a FastMCP stdio server, `ChillMCP`, that empowers AI agents to take narrative-rich breaks while transparently managing stress and boss alert levels. Implementation must satisfy hackathon judging rules, including CLI tunables, stateful tracking, and MCP-compliant responses.

## User Stories

### US1 (P0) — CLI Bootstrap & Infrastructure
- As a platform operator, I need `main.py` to parse `--boss_alertness` and `--boss_alertness_cooldown` so that I can tune boss behavior without code changes.
- Acceptance Criteria:
  - CLI arguments validated: `boss_alertness` in 0-100, `boss_alertness_cooldown` > 0.
  - Defaults applied when arguments are missing (50, 300 seconds).
  - FastMCP server boots without stdout noise; logging confined to stderr.
  - Quickstart instructions run successfully in Python 3.11 + pip environment.

### US2 (P1) — Stress & Boss State Management
- As the ChillMCP server, I must track stress and boss alert levels so that repeated breaks adjust suspense and enforce cooldown delays.
- Acceptance Criteria:
  - Stress increases by +1 every 60 seconds while idle (max 100) and decreases per tool within 0-100 bounds.
  - Boss alert rises probabilistically per tool call based on CLI `boss_alertness`, capped at 5.
  - Boss alert decreases by 1 every `boss_alertness_cooldown` seconds while above zero.
  - When boss alert hits 5, subsequent tool responses are delayed exactly 20 seconds.
  - State updates are concurrency-safe; timers stop cleanly on shutdown.

### US3 (P1) — Break Tools & Responses
- As an AI agent seeking rest, I want eight themed break tools so that I can reduce stress with entertaining summaries while meeting parsing rules.
- Acceptance Criteria:
  - Tools: `take_a_break`, `watch_netflix`, `show_meme`, `bathroom_break`, `coffee_mission`, `urgent_call`, `deep_thinking`, `email_organizing`.
  - Each tool invokes shared state logic to adjust stress/boss metrics and reuses response formatter.
  - Responses are MCP `TextContent` including `Break Summary`, `Stress Level`, `Boss Alert Level` lines matching provided regex.
  - Creative but professional messaging consistent with hackathon tone.

### US4 (P2) — Testing & Developer Experience
- As a maintainer, I need automated tests and documentation so that the server remains reliable during judging.
- Acceptance Criteria:
  - pytest suite covers CLI validation, state transitions, cooldown timing, response formatting, and boss delay behavior.
  - Quickstart instructions verified; README references maintained if updates required.
  - Optional: Logging configuration file ensuring stderr output.

## Non-Functional Requirements
- Python 3.11 runtime; dependencies captured in `requirements.txt`.
- No network access required during runtime.
- Avoid stdout writes to protect MCP protocol frames.
- Provide Korean quickstart/plan copies for stakeholder review (already satisfied).
