- Decision: Use `argparse` in `main.py` to parse `--boss_alertness` and `--boss_alertness_cooldown`, validating integer ranges with defaults (50 and 300) and injecting config into the server.
- Rationale: Aligns with README mandatory CLI support, keeps submission entrypoint simple, and works seamlessly with FastMCP bootstrap.
- Alternatives considered: Manual `sys.argv` parsing (error-prone, lacks help text); external config files (adds I/O complexity and violates "single command" launch requirement).

- Decision: Centralize stress and boss alert tracking in an async-safe `AgentState` dataclass guarded by an `asyncio.Lock` with helper methods for tool interactions and periodic tick updates.
- Rationale: Guarantees consistent state across concurrent tool calls, simplifies testability, and models cooldown/increment logic in one place.
- Alternatives considered: Global module variables (race conditions under concurrency); external cache (overkill for single-process stdio server).

- Decision: Schedule background coroutines for stress accumulation (1 point/min) and boss alert cooldown (per CLI argument) using `asyncio.create_task` with cancellation on shutdown.
- Rationale: Matches README timing rules while leveraging FastMCP's async event loop; ensures predictable behavior during tests by allowing manual tick advancement/mocking.
- Alternatives considered: Incrementing levels during each tool invocation (fails idle stress rule); threading.Timer (adds cross-thread coordination complexity in async app).

- Decision: Format tool outputs with helper that returns MCP `TextContent` containing emoji-rich summary plus `Break Summary`, `Stress Level`, and `Boss Alert Level` lines matching provided regex.
- Rationale: Keeps responses consistent, ensures automated parser compatibility, and supports creative messaging requirement.
- Alternatives considered: Free-form strings in each tool (easy to drift from format); returning JSON (spec expects human-readable text).

- Decision: Implement logging via Python's `logging` module configured to emit to stderr and suppress stdout during normal execution.
- Rationale: RECIPE emphasizes stdout purity for stdio transports; logging module provides filtering and future extensibility.
- Alternatives considered: `print` statements (breaks MCP protocol); third-party loggers (unnecessary dependency).

- Decision: Adopt pytest with `pytest-asyncio` (via built-in `anyio` mode) to cover CLI parsing, state transitions, cooldown delays, and response formatting.
- Rationale: pytest is lightweight, widely supported, and can run asynchronous tests with minimal setup; aligns with README validation scenarios.
- Alternatives considered: unittest (more verbose for async); no automated tests (conflicts with hackathon verification goals).

- Decision: Stub constitution compliance by adhering to common-sense guardrails (stderr logging, modular design, tests-before-implementation) until stakeholders supply real principles.
- Rationale: Constitution file is placeholder; adopting provisional rules enables progress while documenting the gap.
- Alternatives considered: Blocking implementation (stalls hackathon timeline); inventing full constitution (outside scope, needs owner input).
