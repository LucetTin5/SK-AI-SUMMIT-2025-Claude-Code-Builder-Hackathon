## 핵심 엔터티

### AgentState
- **필드**
  - `stress_level: int` (0-100) — 현재 스트레스 점수
  - `boss_alert_level: int` (0-5) — 현재 상사 경계 점수
  - `last_stress_update: datetime` — 마지막 스트레스 증가 시각
  - `last_cooldown_update: datetime` — 마지막 경계 감소 시각
  - `cooldown_seconds: int` — CLI `--boss_alertness_cooldown` 값
  - `alert_chance: int` — CLI `--boss_alertness` 확률(%) 값
  - `rng: random.Random` — 테스트 재현성을 위한 PRNG
- **관계**
  - 서버 컨텍스트가 단일 인스턴스를 소유하며 비동기 락을 통해 접근
- **상태 전이**
  - 스트레스: 매 60초마다 +1, 최대 100
  - 도구 사용 시 스트레스: 1~100 사이 감쇠 후 0으로 클램프
  - 상사 경계: 도구 사용 시 `alert_chance`에 따라 +1, 최대 5
  - 상사 경계 감소: `cooldown_seconds` 간격으로 1씩 감소, 최소 0
  - 경계 5 도달 시 이후 도구 응답은 20초 지연

### ToolDescriptor
- **필드**
  - `name: str` — FastMCP 도구 식별자
  - `description: str` — 사용자 안내 설명
  - `min_relief`, `max_relief: int` — 스트레스 감소 범위
  - `summary_template: str` — 이모지 등 포함된 응답 템플릿
- **관계**
  - `tools.py`에서 선언, 데코레이터가 참조
- **상태 전이**
  - 도구 핸들러의 스트레스 감소 및 요약 생성 파라미터로 사용

### ToolResult
- **필드**
  - `break_summary: str`
  - `stress_level: int`
  - `boss_alert_level: int`
  - `delay_seconds: int` — 0 또는 20초
- **관계**
  - 도구 핸들러 반환 값으로 사용되어 MCP `TextContent`로 변환
- **상태 전이**
  - 갱신된 AgentState 기반 결과를 포함하며 `boss_alert_level == 5`일 경우 지연 적용

## 검증 규칙
- 스트레스/상사 경계는 항상 문서화된 범위 내로 클램프한다.
- CLI 입력은 `0 <= boss_alertness <= 100`, `cooldown > 0`을 만족해야 한다.
- 스트레스 완화 값은 공용 RNG로 지정 범위에서 무작위 선택한다.
- 쿨다운 스케줄러는 종료 시 비동기 태스크를 취소해 dangling 작업을 방지한다.
