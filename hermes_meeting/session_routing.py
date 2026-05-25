"""pre_gateway_dispatch hook: marker to meeting session-key rewrite."""

from __future__ import annotations

import logging
from typing import Any

from .meeting_store import MeetingStore
from .prompts import INJECTION_MARKER_RE

logger = logging.getLogger(__name__)


def make_router(store: MeetingStore):
    async def _router(*, event, gateway: Any = None, session_store: Any = None, **_extra):
        platform = getattr(event.source, "platform", None)
        platform_value = getattr(platform, "value", platform)
        if platform_value != "slack":
            return None

        text = event.text or ""
        match = INJECTION_MARKER_RE.search(text)
        if match:
            meeting_id = match.group(1)
            cleaned_lines = [INJECTION_MARKER_RE.sub("", line) for line in text.splitlines()]
            cleaned = "\n".join(line for line in cleaned_lines if line.strip() or True)
            while cleaned.startswith("\n"):
                cleaned = cleaned[1:]
            event.text = cleaned.strip()

            meeting = await store.get(meeting_id)
            if meeting is not None:
                event.source.thread_id = meeting.session_thread_id
                logger.debug("Routed event to meeting session %s", meeting.session_thread_id)
            else:
                logger.warning("Meeting id %s in marker but not found in store", meeting_id)
        return None

    return _router
