from __future__ import annotations

from ..block_kit.main_panel import build_main_panel
from ..i18n import detect_lang
from ..meeting_store import MeetingStore
from ._base import safe_handler


def register_action_refresh(*, app, store: MeetingStore, profile: str | None) -> None:
    @app.action("hermes_meeting_refresh")
    @safe_handler("action_refresh")
    async def _handler(ack, body, client):
        await ack()
        channel = (body.get("channel") or {}).get("id")
        user = (body.get("user") or {}).get("id")
        lang = detect_lang(slack_locale=(body.get("user") or {}).get("locale"))
        active = await store.list_active(channel_id=channel)
        recent = await store.list_recent_ended(channel_id=channel, limit=3)
        await client.chat_postEphemeral(
            channel=channel,
            user=user,
            blocks=build_main_panel(active=active, recent_ended=recent, lang=lang),
            text="Hermes Meeting Room",
        )
