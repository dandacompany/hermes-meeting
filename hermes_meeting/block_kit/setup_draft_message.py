"""Block Kit blocks for the in-channel setup draft card."""

from __future__ import annotations

from ..i18n import t
from ..meeting_store import Meeting


def build_setup_draft_blocks(meeting: Meeting) -> list[dict]:
    lang = meeting.language
    summary = t(
        "setup_draft.summary",
        lang=lang,
        title=meeting.title,
        goal=meeting.goal,
        parts=", ".join(meeting.participants),
        turns=meeting.turns,
        mode=meeting.mode,
        routing=meeting.routing_mode,
        voice=meeting.voice_mode,
    )
    return [
        {"type": "header", "text": {"type": "plain_text", "text": t("setup_draft.header", lang=lang)}},
        {"type": "section", "text": {"type": "mrkdwn", "text": summary}},
        {"type": "context", "elements": [{"type": "mrkdwn", "text": t("setup_draft.instructions", lang=lang)}]},
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "style": "primary",
                    "action_id": f"hermes_meeting_start__{meeting.id}",
                    "text": {"type": "plain_text", "text": t("btn.start", lang=lang)},
                },
                {
                    "type": "button",
                    "action_id": f"hermes_meeting_cancel_setup__{meeting.id}",
                    "text": {"type": "plain_text", "text": t("btn.cancel", lang=lang)},
                },
            ],
        },
    ]
