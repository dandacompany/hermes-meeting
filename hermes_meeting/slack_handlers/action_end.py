from __future__ import annotations

import re

from ..meeting_store import InvalidTransitionError, MeetingStore
from ..prompts import build_final_prompt
from ._base import safe_handler
from ._injection import inject_to_meeting


_END_PATTERN = re.compile(r"^hermes_meeting_end__(?P<mid>M-[A-Za-z0-9\-]+)$")


def register_action_end(*, app, store: MeetingStore, profile: str | None, adapter, gateway) -> None:
    @app.action(_END_PATTERN)
    @safe_handler("action_end")
    async def _handler(ack, body, client):
        await ack()
        match = _END_PATTERN.match(body["actions"][0]["action_id"])
        if not match:
            return
        meeting = await store.get(match.group("mid"))
        if meeting is None:
            return
        try:
            meeting = await store.transition(meeting.id, status="ended")
        except InvalidTransitionError:
            return
        await inject_to_meeting(
            adapter=adapter,
            gateway=gateway,
            channel_id=meeting.channel_id,
            text=build_final_prompt(meeting),
            meeting_id=meeting.id,
            sender_user_id=body["user"]["id"],
        )
