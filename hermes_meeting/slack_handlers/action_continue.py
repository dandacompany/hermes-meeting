from __future__ import annotations

import re

from ..block_kit.continue_modal import build_continue_modal
from ..i18n import detect_lang
from ..meeting_store import MeetingStore
from ..prompts import build_continue_prompt
from ._base import safe_handler
from ._injection import inject_to_meeting


_CONTINUE_PATTERN = re.compile(r"^hermes_meeting_continue__(?P<mid>M-[A-Za-z0-9\-]+)$")


def register_action_continue(*, app, store: MeetingStore, profile: str | None, adapter, gateway) -> None:
    @app.action(_CONTINUE_PATTERN)
    @safe_handler("action_continue")
    async def _action(ack, body, client):
        await ack()
        match = _CONTINUE_PATTERN.match(body["actions"][0]["action_id"])
        if not match:
            return
        meeting_id = match.group("mid")
        channel_id = (body.get("channel") or {}).get("id")
        lang = detect_lang(slack_locale=(body.get("user") or {}).get("locale"))
        await client.views_open(
            trigger_id=body["trigger_id"],
            view=build_continue_modal(channel_id=channel_id, meeting_id=meeting_id, lang=lang),
        )

    @app.view("hermes_meeting_continue_input")
    @safe_handler("view_continue_input")
    async def _view_submit(ack, body, client):
        await ack()
        channel_id, meeting_id = body["view"]["private_metadata"].split("|", 1)
        message = (body["view"]["state"]["values"].get("message", {}).get("v") or {}).get("value", "")
        meeting = await store.get(meeting_id)
        if meeting is None:
            return
        await inject_to_meeting(
            adapter=adapter,
            gateway=gateway,
            channel_id=channel_id,
            text=build_continue_prompt(meeting, message),
            meeting_id=meeting.id,
            sender_user_id=body["user"]["id"],
        )
