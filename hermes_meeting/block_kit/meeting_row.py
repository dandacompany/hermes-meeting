"""Single-meeting row for the main panel: status-dependent buttons."""

from __future__ import annotations

from ..i18n import Lang, t
from ..meeting_store import Meeting


def build_meeting_row(meeting: Meeting, *, lang: Lang = "en", compact: bool = False) -> list[dict]:
    summary_text = _row_summary(meeting)
    section = {
        "type": "section",
        "text": {"type": "mrkdwn", "text": summary_text},
    }
    if compact or meeting.status in ("ended", "expired", "cancelled"):
        return [section]

    elements = _row_action_elements(meeting, lang=lang)
    if not elements:
        return [section]
    return [section, {"type": "actions", "elements": elements}]


def _row_summary(meeting: Meeting) -> str:
    parts = ", ".join(meeting.participants)
    return f"*{meeting.title}* · _{meeting.status}_ · {meeting.turn_count}/{meeting.turns} · {parts}"


def _row_action_elements(meeting: Meeting, *, lang: Lang) -> list[dict]:
    mid = meeting.id
    if meeting.status == "setup":
        return [
            _button(t("btn.start", lang=lang), f"hermes_meeting_start__{mid}", style="primary"),
            _button(t("btn.cancel", lang=lang), f"hermes_meeting_cancel_setup__{mid}"),
        ]
    if meeting.status in ("active", "paused", "waiting"):
        elements: list[dict] = []
        if meeting.routing_mode == "manual":
            for participant in meeting.participants:
                elements.append(
                    _button(
                        t("btn.next", lang=lang, profile=participant),
                        f"hermes_meeting_next__{mid}__{participant}",
                    )
                )
        elements.append(_button(t("btn.continue", lang=lang), f"hermes_meeting_continue__{mid}"))
        elements.append(_button(t("btn.end", lang=lang), f"hermes_meeting_end__{mid}", style="danger"))
        return elements
    return []


def _button(label: str, action_id: str, *, style: str | None = None) -> dict:
    button = {
        "type": "button",
        "action_id": action_id,
        "text": {"type": "plain_text", "text": label},
    }
    if style:
        button["style"] = style
    return button
