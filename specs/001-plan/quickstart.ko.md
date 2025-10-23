## 준비 사항
- Python 3.11+
- `uv` 또는 `pip` 패키지 관리자
- `pytest` (requirements에 포함)

## 환경 구성
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 서버 실행
```bash
python main.py --boss_alertness 50 --boss_alertness_cooldown 300
```
- `--boss_alertness`: 각 휴식 도구 호출 시 상사 경계가 오를 확률(0-100, 기본 50)
- `--boss_alertness_cooldown`: 상사 경계가 자동으로 1 감소하는 주기(초 단위, 기본 300)

## 제공 도구
- `take_a_break` — 기본 휴식
- `watch_netflix` — 넷플릭스로 힐링
- `show_meme` — 최신 밈 공유
- `bathroom_break` — 화장실 탈출 미션
- `coffee_mission` — 커피 심부름 가장
- `urgent_call` — 급한 전화 작전
- `deep_thinking` — 심오한 척 멍때리기
- `email_organizing` — 이메일 정리 핑계 쇼핑

모든 도구 응답은 다음 형식을 따른다:
```
Break Summary: <설명>
Stress Level: <0-100>
Boss Alert Level: <0-5>
```

## 테스트 실행
```bash
pytest
```
- CLI 파싱, 상태 머신, 20초 지연, 응답 포맷을 검증한다.

## MCP 호스트 연동 (Claude Desktop 예시)
`claude_desktop_config.json`에 다음을 추가:
```json
{
  "mcpServers": {
    "chillmcp": {
      "command": "python",
      "args": [
        "/ABSOLUTE/PATH/TO/PROJECT/main.py",
        "--boss_alertness", "60",
        "--boss_alertness_cooldown", "120"
      ]
    }
  }
}
```
Claude Desktop을 재시작한 후 Tools에서 ChillMCP 서버를 활성화한다.
