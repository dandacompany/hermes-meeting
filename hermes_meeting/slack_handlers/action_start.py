from __future__ import annotations

import re

from ..i18n import detect_lang, t
from ..meeting_store import InvalidTransitionError, MeetingStore
from ..prompts import build_start_prompt, build_start_prompt_manual
from ._base import safe_handler
from ._injection import inject_to_meeting


_START_PATTERN = re.compile(r"^hermes_meeting_start__(?P<mid>M-[A-Za-z0-9\-]+)$")


def register_action_start(*, app, store: MeetingStore, profile: str | None, adapter, gateway) -> None:
    @app.action(_START_PATTERN)
    @safe_handler("action_start")
    async def _handler(ack, body, client):
        await ack()
        match = _START_PATTERN.match(body["actions"][0]["action_id"])
        if not match:
            return
        meeting_id = match.group("mid")
        lang = detect_lang(slack_locale=(body.get("user") or {}).get("locale"))

        meeting = await store.get(meeting_id)
        if meeting is None:
            await _ephemeral(client, body, t("error.meeting_not_found", lang=lang))
            return

        try:
            meeting = await store.transition(meeting_id, status="active")
        except InvalidTransitionError:
            await _ephemeral(client, body, t("error.meeting_already_started", lang=lang))
            return

        prompt_builder = build_start_prompt_manual if meeting.routing_mode == "manual" else build_start_prompt
        await inject_to_meeting(
            adapter=adapter,
            gateway=gateway,
            channel_id=meeting.channel_id,
            text=prompt_builder(meeting),
            meeting_id=meeting.id,
            sender_user_id=body["user"]["id"],
        )


async def _ephemeral(client, body, text: str) -> None:
    channel = (body.get("channel") or {}).get("id")
    user = (body.get("user") or {}).get("id")
    if channel and user:
        await client.chat_postEphemeral(channel=channel, user=user, text=text)
