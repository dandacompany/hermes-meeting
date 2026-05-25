from types import SimpleNamespace

from hermes_meeting.session_routing import make_router
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def _make_event(*, text: str, channel_id: str = "C0001", thread_id: str | None = None):
    return SimpleNamespace(
        text=text,
        source=SimpleNamespace(
            platform=SimpleNamespace(value="slack"),
            chat_id=channel_id,
            thread_id=thread_id,
        ),
    )


async def test_marker_rewrites_thread_id_and_strips_marker(tmp_path):
    from hermes_meeting.meeting_store import MeetingStore

    store = MeetingStore(root=tmp_path)
    meeting = _sample_meeting(id="M-X", channel_id="C1", session_thread_id="meeting:C1:M-X")
    await store.create(meeting)
    router = make_router(store)

    event = _make_event(text="[__HERMES_MEETING_ID__:M-X]\n시작", channel_id="C1")
    result = await router(event=event, gateway=None, session_store=None)
    assert event.source.thread_id == "meeting:C1:M-X"
    assert "__HERMES_MEETING_ID__" not in event.text
    assert event.text.strip() == "시작"
    assert result is None or result.get("action") in (None, "allow")


async def test_no_marker_no_rewrite(tmp_path):
    from hermes_meeting.meeting_store import MeetingStore

    store = MeetingStore(root=tmp_path)
    router = make_router(store)
    event = _make_event(text="일반 멘션", thread_id="thread-abc")
    await router(event=event, gateway=None, session_store=None)
    assert event.source.thread_id == "thread-abc"
    assert event.text == "일반 멘션"


async def test_marker_for_unknown_meeting_strips_but_does_not_rewrite(tmp_path):
    from hermes_meeting.meeting_store import MeetingStore

    store = MeetingStore(root=tmp_path)
    router = make_router(store)
    event = _make_event(text="[__HERMES_MEETING_ID__:M-ghost]\nhello", thread_id="orig")
    await router(event=event, gateway=None, session_store=None)
    assert "__HERMES_MEETING_ID__" not in event.text
    assert event.source.thread_id == "orig"


async def test_non_slack_event_ignored(tmp_path):
    from hermes_meeting.meeting_store import MeetingStore

    store = MeetingStore(root=tmp_path)
    router = make_router(store)
    event = _make_event(text="[__HERMES_MEETING_ID__:M-X]\n시작")
    event.source.platform = SimpleNamespace(value="discord")
    await router(event=event, gateway=None, session_store=None)
    assert "__HERMES_MEETING_ID__" in event.text


async def test_active_meeting_in_channel_passthrough_for_normal_mention(tmp_path):
    from hermes_meeting.meeting_store import MeetingStore

    store = MeetingStore(root=tmp_path)
    meeting = _sample_meeting(id="M-X", channel_id="C1", status="active", session_thread_id="meeting:C1:M-X")
    await store.create(meeting)
    router = make_router(store)
    event = _make_event(text="<@U_MGR> 일반 질문", channel_id="C1", thread_id="thread-normal")
    await router(event=event, gateway=None, session_store=None)
    assert event.source.thread_id == "thread-normal"
