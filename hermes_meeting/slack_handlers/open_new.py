from __future__ import annotations

from ..block_kit.new_meeting_modal import build_new_meeting_modal
from ..i18n import detect_lang
from ..meeting_store import MeetingStore
from ._base import safe_handler


def register_open_new(*, app, store: MeetingStore, profile: str | None) -> None:
    @app.action("hermes_meeting_open_new")
    @safe_handler("open_new")
    async def _handler(ack, body, client):
        await ack()
        channel_id = (body.get("channel") or {}).get("id")
        lang = detect_lang(slack_locale=(body.get("user") or {}).get("locale"))
        await client.views_open(
            trigger_id=body["trigger_id"],
            view=build_new_meeting_modal(channel_id=channel_id, lang=lang),
        )
