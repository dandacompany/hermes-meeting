from __future__ import annotations

from ..block_kit.main_panel import build_main_panel
from ..i18n import detect_lang
from ..meeting_store import MeetingStore
from ._base import safe_handler


def register_slash_meeting(*, app, store: MeetingStore, profile: str | None) -> None:
    @app.command("/meeting")
    @safe_handler("slash_meeting")
    async def _handler(ack, body, client):
        await ack()
        channel_id = body.get("channel_id")
        user_id = body.get("user_id")
        lang = detect_lang(slack_locale=body.get("locale"))

        active = await store.list_active(channel_id=channel_id)
        recent = await store.list_recent_ended(channel_id=channel_id, limit=3)

        await client.chat_postEphemeral(
            channel=channel_id,
            user=user_id,
            blocks=build_main_panel(active=active, recent_ended=recent, lang=lang),
            text="Hermes Meeting Room",
        )
