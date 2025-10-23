# ChillMCP 기능 명세

## 개요
FastMCP stdio 서버 `ChillMCP`를 구현하여 AI 에이전트가 스토리텔링이 풍부한 휴식을 취하면서 스트레스 및 상사 경계 레벨을 투명하게 관리할 수 있도록 한다. 커맨드라인 튜닝, 상태 추적, MCP 규격 응답 등 해커톤 심사 규칙을 반드시 충족해야 한다.

## 사용자 스토리

### US1 (P0) — CLI 부트스트랩 & 인프라
- 플랫폼 운영자로서 `main.py`가 `--boss_alertness`와 `--boss_alertness_cooldown`을 파싱해 주기를 원한다. 그래야 코드 수정 없이 상사의 행동을 조정할 수 있다.
- 수용 기준:
  - CLI 인자는 `boss_alertness` 0-100, `boss_alertness_cooldown` > 0 범위를 검증한다.
  - 인자가 없으면 기본값 50, 300초를 적용한다.
  - FastMCP 서버는 stdout을 더럽히지 않고 stderr에서만 로그를 남긴다.
  - Quickstart 절차가 Python 3.11 + pip 환경에서 문제없이 수행된다.

### US2 (P1) — 스트레스 & 상사 상태 관리
- ChillMCP 서버로서 휴식을 반복할 때마다 긴장감이 조정되고 쿨다운이 적용되도록 스트레스와 경계 레벨을 추적해야 한다.
- 수용 기준:
  - 유휴 상태에서는 60초마다 스트레스가 +1씩 증가(최대 100)하고, 도구별 감소는 0-100 범위로 클램프한다.
  - 상사 경계는 CLI `boss_alertness` 확률에 따라 도구 호출 때마다 +1 증가(최대 5).
  - 상사 경계는 `boss_alertness_cooldown` 초마다 1씩 감소하며 0 아래로 내려가지 않는다.
  - 상사 경계가 5가 되면 이후 도구 응답이 정확히 20초 지연된다.
  - 상태 업데이트는 동시성에 안전하고 타이머는 종료 시 깔끔하게 정리된다.

### US3 (P1) — 휴식 도구 & 응답
- 휴식을 원하는 AI 에이전트로서 8개의 테마 도구를 제공받아 스트레스를 줄이면서도 파싱 규칙을 만족하는 재미있는 요약을 받고 싶다.
- 수용 기준:
  - 도구: `take_a_break`, `watch_netflix`, `show_meme`, `bathroom_break`, `coffee_mission`, `urgent_call`, `deep_thinking`, `email_organizing`.
  - 각 도구는 공통 상태 로직을 호출해 스트레스/상사 수치를 조정하고 공용 응답 포맷터를 재사용한다.
  - 응답은 MCP `TextContent`로 `Break Summary`, `Stress Level`, `Boss Alert Level` 라인을 포함해 제공된 정규식과 호환된다.
  - 해커톤 테마에 맞는 재치 있는 메시지를 유지한다.

### US4 (P2) — 테스트 & 개발 경험
- 유지보수 담당자로서 자동 테스트와 문서를 갖춰 심사 과정에서도 서버가 안정적으로 동작하길 원한다.
- 수용 기준:
  - pytest 스위트는 CLI 검증, 상태 전이, 쿨다운 타이밍, 응답 형식, 상사 지연 동작을 커버한다.
  - Quickstart 지침을 검증하고 필요 시 README 갱신을 반영한다.
  - 선택 사항: stderr 로깅을 보장하는 `logging.conf` 제공.

## 비기능 요구사항
- Python 3.11 런타임, 의존성은 `requirements.txt`에 명시.
- 실행 중 네트워크 액세스가 필요 없어야 한다.
- MCP 프로토콜 프레임을 보호하기 위해 stdout 사용 금지.
- 이해관계자 리뷰용 한국어 Quickstart/계획 복제본 제공(이미 충족됨).
