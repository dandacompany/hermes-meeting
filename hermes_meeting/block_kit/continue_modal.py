from __future__ import annotations

from ..i18n import Lang, t


def build_continue_modal(*, channel_id: str, meeting_id: str, lang: Lang = "en") -> dict:
    return {
        "type": "modal",
        "callback_id": "hermes_meeting_continue_input",
        "private_metadata": f"{channel_id}|{meeting_id}",
        "title": {"type": "plain_text", "text": t("modal.continue.title", lang=lang)},
        "submit": {"type": "plain_text", "text": t("modal.continue.submit", lang=lang)},
        "close": {"type": "plain_text", "text": t("btn.cancel", lang=lang)},
        "blocks": [
            {
                "type": "input",
                "block_id": "message",
                "label": {"type": "plain_text", "text": t("modal.continue.label", lang=lang)},
                "element": {"type": "plain_text_input", "action_id": "v", "multiline": True},
            },
        ],
    }
