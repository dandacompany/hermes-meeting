from __future__ import annotations

import re

from ..i18n import detect_lang, t
from ..meeting_store import MeetingStore
from ..prompts import build_route_prompt
from ._base import safe_handler
from ._injection import inject_to_meeting


_NEXT_PATTERN = re.compile(r"^hermes_meeting_next__(?P<mid>M-[A-Za-z0-9\-]+)__(?P<profile>[a-z0-9_-]+)$")


def register_action_next_speaker(*, app, store: MeetingStore, profile: str | None, adapter, gateway) -> None:
    @app.action(_NEXT_PATTERN)
    @safe_handler("action_next_speaker")
    async def _handler(ack, body, client):
        await ack()
        match = _NEXT_PATTERN.match(body["actions"][0]["action_id"])
        if not match:
            return
        meeting_id = match.group("mid")
        next_profile = match.group("profile")
        lang = detect_lang(slack_locale=(body.get("user") or {}).get("locale"))

        meeting = await store.get(meeting_id)
        if meeting is None:
            await _ephemeral(client, body, t("error.meeting_not_found", lang=lang))
            return

        if next_profile not in meeting.participants:
            await _ephemeral(client, body, f"'{next_profile}' is not a participant of this meeting.")
            return

        await inject_to_meeting(
            adapter=adapter,
            gateway=gateway,
            channel_id=meeting.channel_id,
            text=build_route_prompt(meeting, next_profile=next_profile),
            meeting_id=meeting.id,
            sender_user_id=body["user"]["id"],
        )


async def _ephemeral(client, body, text: str) -> None:
    channel = (body.get("channel") or {}).get("id")
    user = (body.get("user") or {}).get("id")
    if channel and user:
        await client.chat_postEphemeral(channel=channel, user=user, text=text)
