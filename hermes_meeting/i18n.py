"""i18n string table + lang detection. English default, Korean supported."""

from __future__ import annotations

from typing import Literal

Lang = Literal["en", "ko"]

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "main_panel.header": "Hermes Meeting Room",
        "main_panel.subtitle": "Meeting sessions are controlled by this UI, separate from normal @mentions.",
        "main_panel.no_active": "No active meetings.",
        "main_panel.recent_ended": "Recently ended ({n})",
        "btn.new_meeting": "New meeting",
        "btn.refresh": "Refresh",
        "btn.start": "Start",
        "btn.continue": "Continue",
        "btn.next": "Next: {profile}",
        "btn.end": "End",
        "btn.cancel": "Cancel",
        "modal.new.title": "Start a new meeting",
        "modal.new.submit": "Create",
        "modal.new.field.title": "Meeting title",
        "modal.new.field.goal": "Goal / expected output",
        "modal.new.field.parts": "Participants",
        "modal.new.field.turns": "Total turns",
        "modal.new.field.mode": "Mode",
        "modal.new.field.routing": "Routing",
        "modal.new.field.voice": "Voice",
        "modal.new.field.language": "Language",
        "opt.mode.sequential": "sequential",
        "opt.mode.parallel": "parallel",
        "opt.mode.directed": "directed",
        "opt.mode.mixed": "mixed",
        "opt.routing.auto": "auto (auto-route next speaker)",
        "opt.routing.manual": "manual (wait for next-speaker button)",
        "opt.voice.text_only": "text-only",
        "opt.voice.voice_summary": "voice-summary",
        "opt.voice.voice_full": "voice-full",
        "opt.voice.hybrid": "hybrid",
        "opt.lang.en": "English",
        "opt.lang.ko": "한국어",
        "setup_draft.header": "Meeting setup draft",
        "setup_draft.instructions": "Press Start to begin. No participants will be mentioned until you do.",
        "setup_draft.summary": "*Title*: {title}\n*Goal*: {goal}\n*Participants*: {parts}\n*Turns*: {turns}\n*Mode*: {mode}\n*Routing*: {routing}\n*Voice*: {voice}",
        "modal.continue.title": "User intervention",
        "modal.continue.submit": "Send",
        "modal.continue.label": "Message to inject into the meeting",
        "error.slack_api": "Slack API error: {code}",
        "error.generic": "An unexpected error occurred. Check `hermes plugin info hermes-meeting`.",
        "error.meeting_already_started": "This meeting has already started. Refresh the main panel.",
        "error.meeting_not_found": "Meeting not found. It may have been cancelled or expired.",
        "error.scope_missing": "Slack scope '{scope}' is missing. Update the app and reinstall.",
    },
    "ko": {
        "main_panel.header": "Hermes 회의실",
        "main_panel.subtitle": "회의 세션은 이 UI로 제어됩니다. 일반 @멘션과 분리됩니다.",
        "main_panel.no_active": "활성 회의가 없습니다.",
        "main_panel.recent_ended": "최근 종료된 회의 ({n})",
        "btn.new_meeting": "새 회의 시작",
        "btn.refresh": "새로고침",
        "btn.start": "시작",
        "btn.continue": "이어쓰기",
        "btn.next": "다음: {profile}",
        "btn.end": "종료",
        "btn.cancel": "취소",
        "modal.new.title": "새 회의 시작",
        "modal.new.submit": "생성",
        "modal.new.field.title": "회의 제목",
        "modal.new.field.goal": "목표/산출물",
        "modal.new.field.parts": "참여자",
        "modal.new.field.turns": "총 발언턴",
        "modal.new.field.mode": "진행 방식",
        "modal.new.field.routing": "진행 제어",
        "modal.new.field.voice": "음성",
        "modal.new.field.language": "언어",
        "opt.routing.auto": "auto (자동 라우팅)",
        "opt.routing.manual": "manual (다음 발언자 버튼)",
        "opt.lang.en": "English",
        "opt.lang.ko": "한국어",
        "setup_draft.header": "회의 설정 초안",
        "setup_draft.instructions": "시작 버튼을 누르면 회의가 시작됩니다. 시작 전까지 다른 Hermes 앱이 멘션되지 않습니다.",
        "setup_draft.summary": "*제목*: {title}\n*목표*: {goal}\n*참여자*: {parts}\n*턴수*: {turns}\n*진행*: {mode}\n*제어*: {routing}\n*음성*: {voice}",
        "modal.continue.title": "사용자 개입",
        "modal.continue.submit": "보내기",
        "modal.continue.label": "회의에 전달할 메시지",
        "error.slack_api": "Slack API 오류: {code}",
        "error.generic": "예기치 않은 오류가 발생했습니다. `hermes plugin info hermes-meeting`로 확인하세요.",
        "error.meeting_already_started": "이 회의는 이미 시작되었습니다. 메인 패널을 새로고침하세요.",
        "error.meeting_not_found": "회의를 찾을 수 없습니다. 취소되었거나 만료되었을 수 있습니다.",
        "error.scope_missing": "Slack scope '{scope}'가 누락되어 있습니다. 앱을 reinstall하세요.",
    },
}


def t(key: str, lang: Lang = "en", **fmt) -> str:
    table = STRINGS.get(lang) or STRINGS["en"]
    template = table.get(key) or STRINGS["en"].get(key) or key
    return template.format(**fmt) if fmt else template


_LOCALE_PREFIX_MAP: dict[str, Lang] = {"ko": "ko", "en": "en"}


def detect_lang(slack_locale: str | None = None) -> Lang:
    if not slack_locale:
        return "en"
    prefix = slack_locale.split("-", 1)[0].lower()
    return _LOCALE_PREFIX_MAP.get(prefix, "en")
