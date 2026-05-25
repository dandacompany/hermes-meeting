from unittest.mock import AsyncMock, MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers.action_refresh import register_action_refresh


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


async def test_refresh_action_resends_main_panel(tmp_path):
    store = MeetingStore(root=tmp_path)
    app = _fake_app()
    register_action_refresh(app=app, store=store, profile="manager")
    handler = app.actions["hermes_meeting_refresh"]

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"channel": {"id": "C1"}, "user": {"id": "U1", "locale": "en-US"}}
    await handler(ack=ack, body=body, client=client)
    assert client.chat_postEphemeral.called
