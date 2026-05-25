from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.slack_handlers._injection import inject_to_meeting


async def test_inject_dispatches_to_gateway_with_correct_source(monkeypatch):
    adapter = MagicMock()
    adapter._bot_user_id = "U_MGR_BOT"
    adapter.config.profile_name = "manager"
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()

    await inject_to_meeting(
        adapter=adapter,
        gateway=gateway,
        channel_id="C1",
        text="[__HERMES_MEETING_ID__:M-X]\n시작",
        meeting_id="M-X",
        sender_user_id="U_REAL_USER",
    )

    assert gateway.dispatch_event.called
    event = gateway.dispatch_event.call_args.args[0]
    assert "__HERMES_MEETING_ID__:M-X" in event.text
    assert event.source.chat_id == "C1"


async def test_inject_logs_and_swallows_dispatch_error(caplog):
    adapter = MagicMock()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock(side_effect=RuntimeError("gateway down"))

    await inject_to_meeting(
        adapter=adapter,
        gateway=gateway,
        channel_id="C1",
        text="hello",
        meeting_id="M-X",
        sender_user_id="U1",
    )
    assert "gateway down" in caplog.text or "injection failed" in caplog.text.lower()
