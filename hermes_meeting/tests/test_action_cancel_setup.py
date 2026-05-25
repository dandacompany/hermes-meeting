from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.action_cancel_setup import register_action_cancel_setup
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


async def test_cancel_setup_transitions_to_cancelled(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="setup"))
    app = _fake_app()
    register_action_cancel_setup(app=app, store=store, profile="manager")
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    body = {"actions": [{"action_id": "hermes_meeting_cancel_setup__M-X"}], "channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack=ack, body=body, client=MagicMock())

    fresh = await store.get("M-X")
    assert fresh.status == "cancelled"
