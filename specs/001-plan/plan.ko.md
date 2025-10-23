# 구현 계획: ChillMCP 서버

**브랜치**: `001-plan` | **작성일**: 2025-10-22 | **참고 문서**: README.md  
**입력**: `README.md`의 ChillMCP 미션 브리프

## 개요

FastMCP stdio 서버 `ChillMCP`를 구축하여 8개의 휴식 도구를 제공하고, 스트레스와 상사 경계 상태를 관리하며, README 요구사항에 맞는 경계 확률·쿨다운 커맨드라인 옵션을 구현한다. 본 계획은 일관된 상태 관리, MCP 규격 응답, 자동 심사 대응을 위한 검증 훅을 포함한다.

## 기술 환경

**언어/버전**: Python 3.11  
**주요 의존성**: fastmcp>=2.12.0, asyncio, random, dataclasses, typing  
**스토리지**: 메모리 내 상태 싱글톤 (외부 영속성 없음)  
**테스트**: pytest + anyio(비동기 지원)로 CLI·상태 회귀 검증 예정  
**대상 플랫폼**: `python main.py`로 실행되는 STDIO 기반 MCP 서버  
**프로젝트 유형**: 단일 프로세스 CLI/에이전트 서버  
**성능 목표**: 상사 경계 5단계 20초 지연을 제외하고는 응답 지연 없이 처리; 자동 시험에 안정적으로 대응  
**제약**: stdout 사용 금지(로깅은 stderr), 결정적 CLI 파싱, 1분당 스트레스 증가, CLI 기반 상사 경계 쿨다운, 제공된 정규식과 호환되는 응답 형식 유지  
**규모/범위**: 단일 에이전트 세션 중심 구조로 향후 추가 도구 확장 가능

## 헌법 점검

- `.specify/memory/constitution.md`는 자리표시자라 실질적 원칙이 비어 있음. 이해관계자에게 가이드 수립 필요. 그 전까지 README/RECIPE에서 제시한 표준(stderr 로깅, 테스트 중심, 단순성)을 준수하는 것을 임시 기준으로 삼는다.
- 게이트 판단: 상기 임시 가이드에 따라 진행 가능. 헌법이 정식 배포되면 해당 기준에 맞춰 재검토 필요.

## 프로젝트 구조

### 문서 (이번 기능)

```text
specs/001-plan/
├── plan.md
├── research.md          # 0단계 산출물
├── data-model.md        # 1단계 산출물
├── quickstart.md        # 1단계 산출물
├── contracts/           # 1단계 산출물(OpenAPI 스키마)
└── tasks.md             # 2단계 산출물(향후)
```

### 소스 코드 (저장소 루트)

```text
chillmcp/
├── __init__.py
├── config.py            # CLI 파싱, 기본값, 검증
├── state.py             # 스트레스/상사 상태 머신, 타이머
├── tools.py             # FastMCP 도구 구현
├── responses.py         # MCP 응답 및 요약 포맷터
└── lifecycle.py         # 시작 훅, 쿨다운 스케줄러

tests/
├── test_cli.py          # CLI 인자 검증 시나리오
├── test_state.py        # 상태 전이와 쿨다운 타이밍
└── test_tools.py        # 도구 호출 및 응답 스키마 검증

main.py                  # 제출 규정상 필요한 FastMCP 진입점
logging.conf             # (선택) stderr 로깅 설정
```

**구조 결정**: `main.py`는 제출 규칙을 만족하도록 유지하고, 실제 구현은 `chillmcp` 패키지로 모듈화하여 상태 관리, 도구 로직, 포맷팅을 분리한다. 테스트 디렉터리를 별도로 구성해 CLI 값과 상태 머신을 회귀 검증한다.

## 복잡도 추적

> **현재 헌법 위반 사항이 없어 추가 정당화가 필요하지 않다.**
