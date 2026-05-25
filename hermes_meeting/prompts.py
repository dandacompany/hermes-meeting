"""Prompt builders for moderator LLM. Injects meeting context as text events."""

from __future__ import annotations

import re

from .meeting_store import Meeting


INJECTION_MARKER = "[__HERMES_MEETING_ID__:{id}]"
INJECTION_MARKER_RE = re.compile(r"\[__HERMES_MEETING_ID__:([^\]]+)\]")


def _marker(meeting: Meeting) -> str:
    return INJECTION_MARKER.format(id=meeting.id)


def build_start_prompt(meeting: Meeting) -> str:
    if meeting.language == "ko":
        return _build_start_prompt_ko(meeting, manual=False)
    return _build_start_prompt_en(meeting, manual=False)


def build_start_prompt_manual(meeting: Meeting) -> str:
    if meeting.language == "ko":
        return _build_start_prompt_ko(meeting, manual=True)
    return _build_start_prompt_en(meeting, manual=True)


def build_route_prompt(meeting: Meeting, *, next_profile: str) -> str:
    if meeting.language == "ko":
        return _build_route_prompt_ko(meeting, next_profile)
    return _build_route_prompt_en(meeting, next_profile)


def build_final_prompt(meeting: Meeting) -> str:
    if meeting.language == "ko":
        return _build_final_prompt_ko(meeting)
    return _build_final_prompt_en(meeting)


def build_continue_prompt(meeting: Meeting, user_text: str) -> str:
    if meeting.language == "ko":
        return (
            f"{_marker(meeting)}\n"
            f"사용자 개입: {user_text}\n"
            "이 개입을 회의 컨텍스트로 받아들이고 다음 라우팅을 조정하세요."
        )
    return (
        f"{_marker(meeting)}\n"
        f"User intervention: {user_text}\n"
        "Treat this as a meeting-context update and adjust the next route."
    )


def _build_start_prompt_en(meeting: Meeting, *, manual: bool) -> str:
    common = (
        f"{_marker(meeting)}\n"
        "Start the meeting. Meeting metadata follows:\n"
        f"- Title: {meeting.title}\n"
        f"- Goal: {meeting.goal}\n"
        f"- Participants: {', '.join(meeting.participants)}\n"
        f"- Total turns: {meeting.turns}\n"
        f"- Mode: {meeting.mode}\n"
        f"- Voice: {meeting.voice_mode}\n"
    )
    if manual:
        return common + (
            "Routing: manual. Do NOT mention any participant. Write only the "
            "[MEETING] state block and announce that you are waiting for the "
            "user's next-speaker selection from the /meeting UI."
        )
    return common + (
        "Routing: auto. Write the [MEETING] state block and mention exactly one "
        "participant as the first speaker. Use Korean-key meeting block "
        "(주제/모드/음성/발언턴/단계/다음 발언자/요청) only if language=ko, "
        "otherwise use English keys (topic/mode/voice/turns/phase/next/request)."
    )


def _build_route_prompt_en(meeting: Meeting, next_profile: str) -> str:
    return (
        f"{_marker(meeting)}\n"
        f"Manual routing turn: assign the next speaker to {next_profile}. "
        "Write a single routing message mentioning that profile with the "
        "[MEETING] state block updated. Do not route additional turns; stop "
        "after this one."
    )


def _build_final_prompt_en(meeting: Meeting) -> str:
    return (
        f"{_marker(meeting)}\n"
        "End the meeting now. Do not mention any participant. Write a final "
        "message with: decision/synthesis, open questions, next actions, and "
        "the closing line '회의 종료' (or 'Meeting ended' depending on language)."
    )


def _build_start_prompt_ko(meeting: Meeting, *, manual: bool) -> str:
    common = (
        f"{_marker(meeting)}\n"
        "회의를 시작하세요. 회의 메타데이터:\n"
        f"- 제목: {meeting.title}\n"
        f"- 목표: {meeting.goal}\n"
        f"- 참여자: {', '.join(meeting.participants)}\n"
        f"- 총 발언턴: {meeting.turns}\n"
        f"- 진행 방식: {meeting.mode}\n"
        f"- 음성: {meeting.voice_mode}\n"
    )
    if manual:
        return common + (
            "진행 제어: manual. 어떤 참여자도 멘션하지 마세요. [MEETING] 상태 블록만 "
            "작성하고, 사용자가 /meeting UI에서 다음 발언자를 선택하기를 기다린다고 "
            "안내하세요."
        )
    return common + (
        "진행 제어: auto. [MEETING] 상태 블록을 작성하고 첫 번째 참여자 한 명만 "
        "멘션해 회의를 시작하세요. 상태 블록은 한국어 키(주제/모드/음성/발언턴/단계/"
        "다음 발언자/요청)를 사용하세요."
    )


def _build_route_prompt_ko(meeting: Meeting, next_profile: str) -> str:
    return (
        f"{_marker(meeting)}\n"
        f"수동 라우팅 턴: 다음 발언자를 {next_profile}로 배정하세요. "
        "해당 프로필을 한 번만 멘션하면서 [MEETING] 상태 블록을 갱신한 라우팅 "
        "메시지를 작성하세요. 추가 라우팅은 하지 마세요."
    )


def _build_final_prompt_ko(meeting: Meeting) -> str:
    return (
        f"{_marker(meeting)}\n"
        "회의를 종료하세요. 어떤 참여자도 멘션하지 마세요. 결정/종합, 남은 쟁점, "
        "다음 행동을 적고 마지막에 '회의 종료'로 끝내세요."
    )
