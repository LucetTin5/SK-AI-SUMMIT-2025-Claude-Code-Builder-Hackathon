# Tasks: ChillMCP Server

**Input**: Design documents from `/specs/001-plan/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/

**Tests**: Required per US4
**Organization**: Tasks grouped by user story to enable independent implementation and testing.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish project skeleton and shared artifacts

- [X] T001 Create `chillmcp/` package skeleton (`__init__.py`, `config.py`, `state.py`, `responses.py`, `tools.py`, `lifecycle.py`)
- [X] T002 Create `tests/` package with placeholders (`__init__.py`, `test_cli.py`, `test_state.py`, `test_tools.py`)
- [X] T003 Update `.gitignore` to cover Python artifacts (`__pycache__/`, `*.pyc`, `.venv/`, `venv/`, `.pytest_cache/`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST exist before any user story work

- [X] T004 Implement FastMCP bootstrap wrapper in `chillmcp/lifecycle.py` to initialize server, state, and tool registration hooks
- [X] T005 Refactor `main.py` to use `chillmcp.lifecycle` startup and route logging to stderr
- [X] T006 Add `logging.conf` configuring stderr logging and disable stdout prints

**Checkpoint**: Server bootstrap and logging ready — user stories can proceed

---

## Phase 3: User Story 1 — CLI Bootstrap & Infrastructure (Priority: P0) 🎯 MVP

**Goal**: Reliable argument parsing with safe defaults
**Independent Test**: `pytest tests/test_cli.py` validates CLI behavior

### Tests

- [X] T007 [P] [US1] Author CLI parsing tests for valid/invalid arguments in `tests/test_cli.py`

### Implementation

- [X] T008 [US1] Implement `Config` dataclass and `parse_args` in `chillmcp/config.py`
- [X] T009 [US1] Wire parsed config into server startup via `main.py` (depends on T008)

**Checkpoint**: CLI arguments validated with defaults; FastMCP starts cleanly

---

## Phase 4: User Story 2 — Stress & Boss State Management (Priority: P1)

**Goal**: Deterministic state machine with timers and delay logic
**Independent Test**: `pytest tests/test_state.py` verifies transitions & delays

### Tests


- [X] T010 [P] [US2] Write state machine tests covering stress increments/decrements in `tests/test_state.py`
- [X] T011 [P] [US2] Add tests for boss alert cooldown and 20s delay trigger in `tests/test_state.py`

### Implementation

- [X] T012 [US2] Implement `AgentState` dataclass with async-safe methods in `chillmcp/state.py`
- [X] T013 [US2] Implement scheduler utilities (stress tick, cooldown loop) in `chillmcp/lifecycle.py` (depends on T012)
- [X] T014 [US2] Integrate state lifecycle (startup/shutdown hooks) in `main.py` using parsed config (depends on T009, T013)

**Checkpoint**: Stress and boss alert logic function with timers and delay behavior

---

## Phase 5: User Story 3 — Break Tools & Responses (Priority: P1)

**Goal**: Eight entertaining tools with compliant responses
**Independent Test**: `pytest tests/test_tools.py` verifies formatting & state effects

### Tests

- [X] T015 [P] [US3] Add response format and content tests for all tools in `tests/test_tools.py`

### Implementation

- [X] T016 [US3] Implement response formatting helpers in `chillmcp/responses.py`
- [X] T017 [US3] Implement tool descriptors and handlers in `chillmcp/tools.py` (depends on T012, T016)
- [X] T018 [US3] Register tool handlers with FastMCP in `chillmcp/lifecycle.py` (depends on T017)

**Checkpoint**: All tools return correct summaries and adjust state appropriately

---

## Phase 6: User Story 4 — Testing & Developer Experience (Priority: P2)

**Goal**: Maintainable developer workflow with documentation alignment
**Independent Test**: Full `pytest` run and quickstart validation

### Tasks

- [X] T019 [US4] Expand pytest configuration (`pyproject.toml` or `pytest.ini`) to enable asyncio tests
- [X] T020 [US4] Document final CLI defaults and testing steps in `specs/001-plan/quickstart.md`
- [X] T021 [US4] Run `pytest` and capture results in development notes (`docs/` or plan addendum)

**Checkpoint**: Developer experience validated; instructions match implementation

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final refinements and verification

- [X] T022 [P] Verify README.md references (Korean/English) reflect final tool descriptions
- [X] T023 Perform code cleanup & type hints audit across `chillmcp/`
- [X] T024 [P] Ensure `.gitignore` excludes generated artifacts (e.g., `logs/`, `.mypy_cache/`) if created during development

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 → Phase 2**: Setup must complete before foundational work
- **Phase 2 → Phase 3-6**: Foundational bootstrap/logging required before user stories
- **Phase 3 (US1)** unlocks CLI config needed for Phases 4-5 integrations
- **Phase 5 (US3)** depends on Phase 4 state logic
- **Phase 6** can begin after relevant user story artifacts exist
- **Phase 7** is final polish after primary stories implemented

### User Story Dependencies

- **US1**: Depends on Phase 1-2; no other story dependencies
- **US2**: Depends on US1 (config injection) and foundational lifecycle hooks
- **US3**: Depends on US2 (state operations) for stress/boss adjustments
- **US4**: Depends on prior stories to document and test final behavior

### Parallel Opportunities

- Tasks marked [P] within the same phase can execute in parallel (distinct files)
- Once Phase 2 completes, US1-3 test tasks can start concurrently (different test files)
- Documentation (T020) and test execution (T021) may run alongside polish tasks after core functionality stabilizes

---

## Implementation Strategy

### MVP Scope
- Complete Phases 1-3 (through US1) to deliver a server with configurable CLI and clean startup.

### Incremental Delivery
1. Phase 1-2: Establish structure and bootstrap.
2. Phase 3 (US1): Deliver MVP CLI support.
3. Phase 4 (US2): Add state machine with timers for stress/boss levels.
4. Phase 5 (US3): Implement all break tools and formatted responses.
5. Phase 6 (US4): Finalize tests and documentation.
6. Phase 7: Polish and verification tasks.
