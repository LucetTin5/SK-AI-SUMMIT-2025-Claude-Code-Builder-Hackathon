"""FastMCP tool registrations for ChillMCP."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import TYPE_CHECKING, Awaitable, Callable, Dict

from fastmcp import FastMCP

from .config import Config
from .responses import format_response
from .state import AgentState

if TYPE_CHECKING:
    from .lifecycle import LifecycleManager

DELAY_SECONDS = 20


@dataclass(frozen=True)
class ToolDescriptor:
    """Metadata for a ChillMCP break tool."""

    name: str
    headline: str
    summary: str
    min_relief: int
    max_relief: int
    description: str


TOOL_DESCRIPTORS: tuple[ToolDescriptor, ...] = (
    ToolDescriptor(
        name="take_a_break",
        headline="😌 미니 휴식 모드 — 어깨를 쭉 펴고 심호흡!",
        summary="어깨 스트레칭과 심호흡으로 긴장을 풀었습니다.",
        min_relief=12,
        max_relief=22,
        description="기본 휴식 도구: 심호흡과 스트레칭으로 스트레스를 낮춥니다.",
    ),
    ToolDescriptor(
        name="watch_netflix",
        headline="🎬 넷플릭스 미니 몰아보기 — 다음 화가 궁금해!",
        summary="짧은 시리즈 한 편으로 머리를 식혔습니다.",
        min_relief=18,
        max_relief=30,
        description="넷플릭스 하이라이트를 보며 에너지를 충전합니다.",
    ),
    ToolDescriptor(
        name="show_meme",
        headline="😂 오늘의 최고의 밈 발견!",
        summary="사무실을 들썩이게 한 밈으로 웃음을 터뜨렸습니다.",
        min_relief=8,
        max_relief=18,
        description="최신 밈으로 즉각적인 웃음을 선사합니다.",
    ),
    ToolDescriptor(
        name="bathroom_break",
        headline="🚻 화장실 미션 — 비밀 휴대폰 타임",
        summary="화장실에서 몰래 스크롤하며 평온을 되찾았습니다.",
        min_relief=20,
        max_relief=35,
        description="화장실에 다녀오는 척하며 여유 시간을 확보합니다.",
    ),
    ToolDescriptor(
        name="coffee_mission",
        headline="☕ 커피 레이드 — 동료들과 라운드",
        summary="커피머신 앞 수다로 머리를 환기했습니다.",
        min_relief=15,
        max_relief=28,
        description="커피 타러 가는 길에 느긋한 산책을 즐깁니다.",
    ),
    ToolDescriptor(
        name="urgent_call",
        headline="📞 급한 전화인 척 — 회의실 탈출 성공",
        summary="전화 통화하는 척 하며 조용한 공간에서 숨 돌렸습니다.",
        min_relief=17,
        max_relief=26,
        description="급한 전화를 핑계로 잠시 자리를 벗어납니다.",
    ),
    ToolDescriptor(
        name="deep_thinking",
        headline="🧠 깊은 고민 모드 — 창 밖 응시",
        summary="깊은 통찰을 가장하며 멍때리기 성공.",
        min_relief=10,
        max_relief=20,
        description="생각에 잠긴 척하며 조용히 재충전합니다.",
    ),
    ToolDescriptor(
        name="email_organizing",
        headline="📬 이메일 정리 — 사실은 장바구니 정리",
        summary="이메일 정리 핑계로 온라인 쇼핑을 살짝 즐겼습니다.",
        min_relief=9,
        max_relief=19,
        description="이메일 박스를 정리하는 척하면서 마음을 환기합니다.",
    ),
)


def register_tools(
    server: FastMCP,
    state: AgentState,
    config: Config,
    lifecycle: "LifecycleManager",
) -> None:
    """Register ChillMCP tools on the provided FastMCP server."""

    registry: Dict[str, Callable[[], Awaitable[str]]] = {}

    for descriptor in TOOL_DESCRIPTORS:
        handler = _register_single_tool(
            server=server,
            state=state,
            lifecycle=lifecycle,
            descriptor=descriptor,
        )
        registry[descriptor.name] = handler

    setattr(server, "_chillmcp_tools", registry)


def _register_single_tool(
    *,
    server: FastMCP,
    state: AgentState,
    lifecycle: "LifecycleManager",
    descriptor: ToolDescriptor,
) -> Callable[[], Awaitable[str]]:
    async def handler(desc: ToolDescriptor = descriptor) -> str:
        await lifecycle.ensure_started()

        outcome = await state.apply_break(
            relief_range=(desc.min_relief, desc.max_relief)
        )

        if outcome.delay_required:
            await asyncio.sleep(DELAY_SECONDS)

        summary_line = f"{desc.summary} (스트레스 -{outcome.stress_relief})"
        headline = desc.headline

        return format_response(
            headline=headline,
            summary=summary_line,
            stress_level=outcome.stress_level,
            boss_alert_level=outcome.boss_alert_level,
        )

    handler.__name__ = descriptor.name
    handler.__doc__ = descriptor.description

    registered = server.tool()(handler)
    handler.tool = registered  # type: ignore[attr-defined]
    return handler
