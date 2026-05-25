"""Main /meeting ephemeral panel: header + new button + active rows + ended rows."""

from __future__ import annotations

from ..i18n import Lang, t
from ..meeting_store import Meeting
from .meeting_row import build_meeting_row


def build_main_panel(
    *,
    active: list[Meeting],
    recent_ended: list[Meeting],
    lang: Lang = "en",
) -> list[dict]:
    blocks: list[dict] = [
        {"type": "header", "text": {"type": "plain_text", "text": t("main_panel.header", lang=lang)}},
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": t("main_panel.subtitle", lang=lang)}],
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "action_id": "hermes_meeting_open_new",
                    "text": {"type": "plain_text", "text": t("btn.new_meeting", lang=lang)},
                    "style": "primary",
                },
                {
                    "type": "button",
                    "action_id": "hermes_meeting_refresh",
                    "text": {"type": "plain_text", "text": t("btn.refresh", lang=lang)},
                },
            ],
        },
        {"type": "divider"},
    ]

    if not active:
        blocks.append({
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": t("main_panel.no_active", lang=lang)}],
        })
    else:
        for meeting in active:
            blocks.extend(build_meeting_row(meeting, lang=lang))

    if recent_ended:
        blocks.append({"type": "divider"})
        blocks.append({
            "type": "context",
            "elements": [{
                "type": "mrkdwn",
                "text": "*" + t("main_panel.recent_ended", lang=lang, n=len(recent_ended)) + "*",
            }],
        })
        for meeting in recent_ended:
            blocks.extend(build_meeting_row(meeting, lang=lang, compact=True))

    return blocks
