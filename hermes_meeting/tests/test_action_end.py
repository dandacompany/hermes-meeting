from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.action_end import register_action_end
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


async def test_end_action_transitions_and_injects_final(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="active"))
    app = _fake_app()
    adapter = MagicMock()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()

    register_action_end(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    body = {"actions": [{"action_id": "hermes_meeting_end__M-X"}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=MagicMock())

    fresh = await store.get("M-X")
    assert fresh.status == "ended"
    assert gateway.dispatch_event.called
    assert "M-X" in gateway.dispatch_event.call_args.args[0].text
