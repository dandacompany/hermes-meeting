from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.action_next_speaker import register_action_next_speaker
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def _fake_app():
    app = MagicMock()
    app.actions = {}

    def action(pattern):
        def deco(fn):
            app.actions[pattern] = fn
            return fn
        return deco

    app.action = action
    return app


async def test_next_speaker_action_injects_route_prompt(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="active", routing_mode="manual", participants=["contents", "family"]))
    app = _fake_app()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()
    adapter = MagicMock()
    adapter._bot_user_id = "U_BOT"

    register_action_next_speaker(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    body = {"actions": [{"action_id": "hermes_meeting_next__M-X__contents"}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=MagicMock())

    injected = gateway.dispatch_event.call_args.args[0]
    assert "contents" in injected.text.lower()
    assert "M-X" in injected.text


async def test_next_speaker_rejects_unknown_profile(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="active", routing_mode="manual", participants=["contents"]))
    app = _fake_app()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()
    adapter = MagicMock()

    register_action_next_speaker(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"actions": [{"action_id": "hermes_meeting_next__M-X__economy"}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=client)
    assert not gateway.dispatch_event.called
    assert client.chat_postEphemeral.called
