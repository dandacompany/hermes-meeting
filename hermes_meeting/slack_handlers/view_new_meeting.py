from __future__ import annotations

import secrets
from datetime import datetime, timezone

from ..block_kit.setup_draft_message import build_setup_draft_blocks
from ..i18n import detect_lang
from ..meeting_store import Meeting, MeetingStore
from ._base import safe_handler


def register_view_new_meeting(
    *, app, store: MeetingStore, profile: str | None, bot_user_id: str
) -> None:
    @app.view("hermes_meeting_new_meeting")
    @safe_handler("view_new_meeting")
    async def _handler(ack, body, client):
        await ack()
        channel_id = body["view"]["private_metadata"]
        values = body["view"]["state"]["values"]

        creator_id = body["user"]["id"]
        lang_default = detect_lang(slack_locale=body["user"].get("locale"))
        lang = _select(values, "language", default=lang_default)
        participants = _multi_select(values, "participants")
        meeting = _build_meeting(
            channel_id=channel_id,
            creator_id=creator_id,
            profile=profile or "manager",
            bot_user_id=bot_user_id,
            title=_text(values, "title"),
            goal=_text(values, "goal"),
            participants=participants,
            turns=int(_text(values, "turns") or 6),
            mode=_select(values, "mode", default="sequential"),
            routing_mode=_radio(values, "routing", default="auto"),
            voice_mode=_select(values, "voice", default="text-only"),
            language=lang,
        )
        await store.create(meeting)

        try:
            auth = await client.auth_test()
            team_id = auth.get("team_id", "")
        except Exception:
            team_id = ""
        if team_id:
            meeting = await store.update(meeting.id, team_id=team_id)

        posted = await client.chat_postMessage(
            channel=channel_id,
            blocks=build_setup_draft_blocks(meeting),
            text=meeting.title,
        )
        await store.update(
            meeting.id,
            setup_draft_message={
                "channel": posted.get("channel", channel_id),
                "ts": posted.get("ts", ""),
            },
        )


def _build_meeting(
    *,
    channel_id,
    creator_id,
    profile,
    bot_user_id,
    title,
    goal,
    participants,
    turns,
    mode,
    routing_mode,
    voice_mode,
    language,
) -> Meeting:
    mid = _new_meeting_id()
    now = datetime.now(timezone.utc)
    return Meeting(
        id=mid,
        channel_id=channel_id,
        channel_name="",
        team_id="",
        created_by=creator_id,
        created_at=now,
        updated_at=now,
        moderator_profile=profile,
        moderator_bot_user_id=bot_user_id,
        title=title,
        goal=goal,
        participants=participants,
        turns=turns,
        mode=mode,
        routing_mode=routing_mode,
        voice_mode=voice_mode,
        language=language,
        status="setup",
        phase="framing",
        turn_count=0,
        current_speaker=None,
        pending_speakers=list(participants),
        completed_speakers=[],
        last_event="created",
        session_thread_id=f"meeting:{channel_id}:{mid}",
        setup_draft_message=None,
        ended_at=None,
        final_summary=None,
    )


def _new_meeting_id() -> str:
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    suffix = secrets.token_hex(3).upper()
    return f"M-{today}-{suffix}"


def _text(values, block_id: str) -> str:
    return (values.get(block_id, {}).get("v") or {}).get("value", "")


def _select(values, block_id: str, *, default=None) -> str:
    selected = (values.get(block_id, {}).get("v") or {}).get("selected_option")
    return selected.get("value") if selected else default


def _radio(values, block_id: str, *, default=None) -> str:
    return _select(values, block_id, default=default)


def _multi_select(values, block_id: str) -> list[str]:
    options = (values.get(block_id, {}).get("v") or {}).get("selected_options") or []
    return [option["value"] for option in options]
