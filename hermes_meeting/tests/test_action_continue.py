from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.action_continue import register_action_continue
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def _fake_app():
    app = MagicMock()
    app.actions = {}
    app.views = {}

    def action(pattern):
        def deco(fn):
            app.actions[pattern] = fn
            return fn
        return deco

    def view(callback_id):
        def deco(fn):
            app.views[callback_id] = fn
            return fn
        return deco

    app.action = action
    app.view = view
    return app


async def test_continue_action_opens_modal(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="active"))
    app = _fake_app()
    adapter = MagicMock()
    gateway = MagicMock()

    register_action_continue(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    handler = next(iter(app.actions.values()))

    ack = AsyncMock()
    client = MagicMock()
    client.views_open = AsyncMock()
    body = {
        "actions": [{"action_id": "hermes_meeting_continue__M-X"}],
        "trigger_id": "trig",
        "channel": {"id": "C1"},
        "user": {"id": "U1", "locale": "en-US"},
    }
    await handler(ack=ack, body=body, client=client)
    view = client.views_open.call_args.kwargs["view"]
    assert view["callback_id"] == "hermes_meeting_continue_input"
    assert "C1" in view["private_metadata"]
    assert "M-X" in view["private_metadata"]


async def test_continue_submission_injects_user_message(tmp_path):
    store = MeetingStore(root=tmp_path)
    await store.create(_sample_meeting(id="M-X", status="active"))
    app = _fake_app()
    adapter = MagicMock()
    gateway = MagicMock()
    gateway.dispatch_event = AsyncMock()

    register_action_continue(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway)
    submission_handler = app.views["hermes_meeting_continue_input"]

    ack = AsyncMock()
    client = MagicMock()
    body = {
        "view": {
            "private_metadata": "C1|M-X",
            "state": {"values": {"message": {"v": {"value": "결정 기준을 ROI로 바꿔주세요"}}}},
        },
        "user": {"id": "U1"},
    }
    await submission_handler(ack=ack, body=body, client=client)
    injected = gateway.dispatch_event.call_args.args[0]
    assert "ROI" in injected.text
    assert "M-X" in injected.text
