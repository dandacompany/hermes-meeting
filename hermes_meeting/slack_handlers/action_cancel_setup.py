from __future__ import annotations

import re

from ..meeting_store import InvalidTransitionError, MeetingStore
from ._base import safe_handler


_PATTERN = re.compile(r"^hermes_meeting_cancel_setup__(?P<mid>M-[A-Za-z0-9\-]+)$")


def register_action_cancel_setup(*, app, store: MeetingStore, profile: str | None) -> None:
    @app.action(_PATTERN)
    @safe_handler("action_cancel_setup")
    async def _handler(ack, body, client):
        await ack()
        match = _PATTERN.match(body["actions"][0]["action_id"])
        if not match:
            return
        try:
            await store.transition(match.group("mid"), status="cancelled")
        except InvalidTransitionError:
            return
