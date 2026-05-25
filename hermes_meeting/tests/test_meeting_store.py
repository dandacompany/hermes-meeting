import pytest
from datetime import datetime, timezone

from hermes_meeting.meeting_store import (
    Meeting,
    MeetingStore,
    InvalidTransitionError,
    MeetingNotFoundError,
    MeetingStoreCorruptedError,
)


def _sample_meeting(**overrides):
    base = dict(
        id="M-2026-05-24-A4F2K9",
        channel_id="C0001",
        channel_name="회의실-1",
        team_id="T0001",
        created_by="U0001",
        created_at=datetime(2026, 5, 24, 10, 15, tzinfo=timezone.utc),
        updated_at=datetime(2026, 5, 24, 10, 15, tzinfo=timezone.utc),
        moderator_profile="manager",
        moderator_bot_user_id="U_MGR_BOT",
        title="유튜브 영상 기획",
        goal="주제 후보 3개",
        participants=["contents", "family"],
        turns=6,
        mode="sequential",
        routing_mode="auto",
        voice_mode="text-only",
        language="en",
        status="setup",
        phase="framing",
        turn_count=0,
        current_speaker=None,
        pending_speakers=[],
        completed_speakers=[],
        last_event="created",
        session_thread_id="meeting:C0001:M-2026-05-24-A4F2K9",
        setup_draft_message=None,
        ended_at=None,
        final_summary=None,
    )
    base.update(overrides)
    return Meeting(**base)


async def test_create_and_get(tmp_path):
    store = MeetingStore(root=tmp_path)
    m = _sample_meeting()
    await store.create(m)
    fetched = await store.get(m.id)
    assert fetched is not None
    assert fetched.id == m.id
    assert fetched.title == "유튜브 영상 기획"


async def test_get_returns_none_for_missing(tmp_path):
    store = MeetingStore(root=tmp_path)
    assert await store.get("M-missing") is None
