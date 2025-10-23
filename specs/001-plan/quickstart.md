## Prerequisites
- Python 3.11+
- `uv` or `pip` for dependency management
- `pytest` (installed via requirements)

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the Server
```bash
python main.py --boss_alertness 50 --boss_alertness_cooldown 300
```
- `--boss_alertness`: 0-100 probability that Boss Alert Level increases after each break (default 50).
- `--boss_alertness_cooldown`: seconds between automatic Boss Alert decrements (default 300).
- `--rng-seed`: optional deterministic seed for testing/debugging (default: random seed).

## Available Tools
- `take_a_break` — 기본 휴식 도구
- `watch_netflix` — 넷플릭스 힐링 세션
- `show_meme` — 최신 밈 소개
- `bathroom_break` — 화장실 탈출 미션
- `coffee_mission` — 커피 타러 한바퀴
- `urgent_call` — 급한 전화 작전
- `deep_thinking` — 심오한 척 휴식
- `email_organizing` — 이메일 정리 빙자 쇼핑

All tools return:
```
Break Summary: <text>
Stress Level: <0-100>
Boss Alert Level: <0-5>
```

## Testing
```bash
python3 -m pytest
```
- Test suite covers CLI parsing, state transitions, cooldown timing, tool formatting, and boss-alert delay behavior.

## MCP Host Integration (Claude Desktop example)
Add to `claude_desktop_config.json`:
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
Restart Claude Desktop and enable the ChillMCP server under Tools.
