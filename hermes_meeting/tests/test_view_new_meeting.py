from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.open_new import register_open_new
from hermes_meeting.slack_handlers.view_new_meeting import register_view_new_meeting


def _fake_app():
    app = MagicMock()
    app.actions = {}
    app.views = {}

    def action(action_id):
        def deco(fn):
            app.actions[action_id] = fn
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


async def test_open_new_action_opens_modal_with_channel_metadata(tmp_path):
    store = MeetingStore(root=tmp_path)
    app = _fake_app()
    register_open_new(app=app, store=store, profile="manager")

    ack = AsyncMock()
    client = MagicMock()
    client.views_open = AsyncMock()
    body = {
        "trigger_id": "trig123",
        "channel": {"id": "C1"},
        "user": {"id": "U1", "locale": "en-US"},
    }
    await app.actions["hermes_meeting_open_new"](ack=ack, body=body, client=client)
    ack.assert_called_once()
    view = client.views_open.call_args.kwargs["view"]
    assert view["callback_id"] == "hermes_meeting_new_meeting"
    assert view["private_metadata"] == "C1"


async def test_view_submission_creates_meeting_and_posts_setup_draft(tmp_path):
    store = MeetingStore(root=tmp_path)
    app = _fake_app()
    register_view_new_meeting(app=app, store=store, profile="manager", bot_user_id="U_MGR_BOT")

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postMessage = AsyncMock(return_value={"ts": "1234.5", "channel": "C1"})
    client.auth_test = AsyncMock(return_value={"team_id": "T1"})

    body = {
        "user": {"id": "U_CREATOR", "locale": "en-US"},
        "view": {
            "private_metadata": "C1",
            "state": {"values": {
                "title": {"v": {"value": "Test Meeting"}},
                "goal": {"v": {"value": "decide"}},
                "participants": {"v": {"selected_options": [{"value": "contents"}, {"value": "family"}]}},
                "turns": {"v": {"value": "6"}},
                "mode": {"v": {"selected_option": {"value": "sequential"}}},
                "routing": {"v": {"selected_option": {"value": "auto"}}},
                "voice": {"v": {"selected_option": {"value": "text-only"}}},
                "language": {"v": {"selected_option": {"value": "en"}}},
            }},
        },
    }
    await app.views["hermes_meeting_new_meeting"](ack=ack, body=body, client=client)
    ack.assert_called_once()
    actives = await store.list_active(channel_id="C1")
    assert len(actives) == 1
    assert actives[0].title == "Test Meeting"
    assert actives[0].participants == ["contents", "family"]
    assert actives[0].turns == 6
    assert client.chat_postMessage.called
