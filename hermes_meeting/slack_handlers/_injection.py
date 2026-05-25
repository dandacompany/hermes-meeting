"""Inject synthetic MessageEvent into Hermes gateway to drive moderator LLM."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from types import SimpleNamespace

logger = logging.getLogger(__name__)


async def inject_to_meeting(
    *,
    adapter,
    gateway,
    channel_id: str,
    text: str,
    meeting_id: str,
    sender_user_id: str,
) -> None:
    try:
        event = _build_synthetic_event(
            adapter=adapter,
            channel_id=channel_id,
            text=text,
            sender_user_id=sender_user_id,
        )
        await gateway.dispatch_event(event)
    except Exception:
        logger.exception("hermes-meeting: injection failed (meeting=%s)", meeting_id)


def _build_synthetic_event(*, adapter, channel_id: str, text: str, sender_user_id: str):
    try:
        from gateway.events import MessageEvent, MessageSource
    except Exception:
        MessageEvent = None
        MessageSource = None

    source_payload = dict(
        platform="slack",
        chat_id=channel_id,
        user_id=sender_user_id,
        thread_id=None,
    )
    if MessageEvent and MessageSource:
        source = MessageSource(**source_payload)
        return MessageEvent(text=text, source=source, ts=datetime.now(timezone.utc))

    return SimpleNamespace(
        text=text,
        source=SimpleNamespace(
            platform=SimpleNamespace(value="slack"),
            chat_id=channel_id,
            user_id=sender_user_id,
            thread_id=None,
        ),
        ts=datetime.now(timezone.utc),
    )
