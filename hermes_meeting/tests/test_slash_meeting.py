import json
from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.slash_meeting import register_slash_meeting
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def _fake_app():
    app = MagicMock()
    app.commands = {}

    def cmd(pattern):
        def decorator(fn):
            app.commands[pattern] = fn
            return fn
        return decorator

    app.command = cmd
    return app


async def test_slash_renders_main_panel_with_active_meeting(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", channel_id="C1", status="active"))

    app = _fake_app()
    register_slash_meeting(app=app, store=store, profile="manager")
    handler = app.commands["/meeting"]

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"channel_id": "C1", "user_id": "U1", "trigger_id": "trig"}

    await handler(ack=ack, body=body, client=client)
    ack.assert_called_once()
    assert client.chat_postEphemeral.called
    blocks = client.chat_postEphemeral.call_args.kwargs["blocks"]
    blob = json.dumps(blocks)
    assert "M-X" in blob


async def test_slash_korean_locale_renders_korean(tmp_path):
    store = MeetingStore(root=tmp_path)
    app = _fake_app()
    register_slash_meeting(app=app, store=store, profile="manager")
    handler = app.commands["/meeting"]

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"channel_id": "C1", "user_id": "U1", "trigger_id": "trig", "locale": "ko-KR"}

    await handler(ack=ack, body=body, client=client)
    blob = json.dumps(client.chat_postEphemeral.call_args.kwargs["blocks"], ensure_ascii=False)
    assert "새 회의 시작" in blob
