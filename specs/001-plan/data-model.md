## Core Entities

### AgentState
- **Fields**
  - `stress_level: int` (0-100) — current stress score
  - `boss_alert_level: int` (0-5) — current boss suspicion score
  - `last_stress_update: datetime` — wall-clock of most recent stress increment
  - `last_cooldown_update: datetime` — wall-clock of most recent boss cooldown decrement
  - `cooldown_seconds: int` — value injected from CLI (`--boss_alertness_cooldown`)
  - `alert_chance: int` — probability % from CLI (`--boss_alertness`)
  - `rng: random.Random` — seeded PRNG for reproducible tests
- **Relationships**
  - Owned by singleton server context; read/write through async lock
- **State Transitions**
  - Stress increases by +1 every 60 seconds of idle time until capped at 100.
  - Stress decreases by tool-specific amount (1-100) clamped to 0.
  - Boss alert increases by 0/1 per tool based on `alert_chance`, capped at 5.
  - Boss alert decreases by 1 every `cooldown_seconds` while >0, not below 0.
  - When alert hits 5, subsequent tool calls incur 20s delay before response.

### ToolDescriptor
- **Fields**
  - `name: str` — FastMCP tool identifier
  - `description: str` — user-facing explanation
  - `min_relief: int` / `max_relief: int` — stress reduction bounds
  - `summary_template: str` — text template with emojis + placeholders
- **Relationships**
  - Declared in `tools.py`; consumed by decorator functions.
- **State Transitions**
  - Used to parameterize tool handler to compute stress drop and summary.

### ToolResult
- **Fields**
  - `break_summary: str`
  - `stress_level: int`
  - `boss_alert_level: int`
  - `delay_seconds: int` (computed; 0 or 20)
- **Relationships**
  - Returned by tool handlers; formatted into MCP `TextContent`.
- **State Transitions**
  - Derived from post-update AgentState; delay applied when `boss_alert_level == 5`.

## Validation Rules
- Stress/boss values must stay within documented ranges, enforce via `max(min())`.
- CLI inputs validated: `0 <= boss_alertness <= 100`, `cooldown > 0`.
- Tool relief values randomized within descriptor bounds using shared RNG.
- Cooldown scheduler handles event-loop cancellation on shutdown to prevent orphan tasks.
