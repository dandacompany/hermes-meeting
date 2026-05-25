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


async def test_list_active(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-A", status="active"))
    await store.create(_sample_meeting(id="M-B", status="setup"))
    await store.create(_sample_meeting(id="M-C", status="ended"))
    active = await store.list_active()
    ids = sorted(m.id for m in active)
    assert ids == ["M-A", "M-B"]


async def test_list_active_filtered_by_channel(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-A", channel_id="C1", status="active"))
    await store.create(_sample_meeting(id="M-B", channel_id="C2", status="active"))
    active = await store.list_active(channel_id="C1")
    assert {m.id for m in active} == {"M-A"}


async def test_list_recent_ended(tmp_path):
    store = MeetingStore(root=tmp_path)
    for i in range(5):
        await store.create(_sample_meeting(id=f"M-{i}", status="ended", channel_id="C1"))
    recent = await store.list_recent_ended(channel_id="C1", limit=3)
    assert len(recent) == 3


async def test_update_fields(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", turn_count=0))
    updated = await store.update("M-X", turn_count=3, current_speaker="contents")
    assert updated.turn_count == 3
    assert updated.current_speaker == "contents"
    fresh = await store.get("M-X")
    assert fresh.updated_at > fresh.created_at


async def test_update_missing_raises(tmp_path):
    store = MeetingStore(root=tmp_path)
    with pytest.raises(MeetingNotFoundError):
        await store.update("M-missing", status="active")


async def test_transition_valid(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="setup"))
    m = await store.transition("M-X", status="active")
    assert m.status == "active"


async def test_transition_invalid_raises(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="cancelled"))
    with pytest.raises(InvalidTransitionError):
        await store.transition("M-X", status="active")


async def test_find_by_session_thread(tmp_path):
    store = MeetingStore(root=tmp_path)
    m = _sample_meeting(id="M-X", session_thread_id="meeting:C1:M-X")
    await store.create(m)
    found = await store.find_by_session_thread("meeting:C1:M-X")
    assert found.id == "M-X"
    assert await store.find_by_session_thread("meeting:C1:does-not-exist") is None


async def test_get_active_in_channel(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-A", channel_id="C1", status="setup"))
    await store.create(_sample_meeting(id="M-B", channel_id="C1", status="active"))
    await store.create(_sample_meeting(id="M-C", channel_id="C2", status="active"))
    in_c1 = await store.get_active_in_channel("C1")
    assert in_c1.id == "M-B"


async def test_atomic_write_leaves_no_tmp_files(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X"))
    tmp_files = list(tmp_path.glob("*.tmp.*"))
    assert tmp_files == []


async def test_backup_is_created_on_write(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-A"))
    await store.create(_sample_meeting(id="M-B"))
    assert (tmp_path / "meetings.json.bak").exists()


async def test_corrupted_file_restored_from_backup(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-A"))
    await store.create(_sample_meeting(id="M-B"))
    (tmp_path / "meetings.json").write_text("{ broken json")
    store2 = MeetingStore(root=tmp_path)
    m = await store2.get("M-A")
    assert m is not None


async def test_corrupted_file_no_backup_raises(tmp_path):
    (tmp_path / "meetings.json").write_text("{ broken json")
    with pytest.raises(MeetingStoreCorruptedError):
        MeetingStore(root=tmp_path)
