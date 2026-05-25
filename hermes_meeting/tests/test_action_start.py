from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.action_start import register_action_start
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


async def test_start_action_transitions_status_and_injects(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="setup", routing_mode="auto"))
    app = _fake_app()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()
    adapter = MagicMock()
    adapter._bot_user_id = "U_MGR_BOT"

    register_action_start(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(v for k, v in app.actions.items() if (isinstance(k, str) and "start" in k) or (hasattr(k, "pattern") and "start" in k.pattern))

    ack = AsyncMock()
    client = MagicMock()
    body = {"actions": [{"action_id": "hermes_meeting_start__M-X", "value": ""}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=client)

    fresh = await store.get("M-X")
    assert fresh.status == "active"
    assert gateway.dispatch_event.called
    injected = gateway.dispatch_event.call_args.args[0]
    assert "__HERMES_MEETING_ID__:M-X" in injected.text


async def test_start_action_manual_routing_uses_manual_prompt(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="setup", routing_mode="manual"))
    app = _fake_app()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()
    adapter = MagicMock()
    adapter._bot_user_id = "U_BOT"

    register_action_start(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    body = {"actions": [{"action_id": "hermes_meeting_start__M-X"}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=MagicMock())

    text = gateway.dispatch_event.call_args.args[0].text
    assert ("mention" in text.lower()) or ("멘션하지" in text)


async def test_start_action_rejects_invalid_transition(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="ended"))
    app = _fake_app()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()
    adapter = MagicMock()

    register_action_start(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"actions": [{"action_id": "hermes_meeting_start__M-X"}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=client)
    assert not gateway.dispatch_event.called
    assert client.chat_postEphemeral.called
