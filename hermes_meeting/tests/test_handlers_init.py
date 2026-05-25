from unittest.mock import MagicMock

from hermes_meeting.meeting_store import MeetingStore
from hermes_meeting.slack_handlers import register_all_handlers


def _fake_app():
    app = MagicMock()
    app.actions = {}
    app.views = {}
    app.commands = {}

    def cmd(pattern):
        def deco(fn):
            app.commands[pattern] = fn
            return fn
        return deco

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

    app.command = cmd
    app.action = action
    app.view = view
    return app


def test_register_all_handlers_registers_expected(tmp_path):
    store = MeetingStore(root=tmp_path)
    app = _fake_app()
    adapter = MagicMock()
    adapter._bot_user_id = "U_BOT"
    gateway = MagicMock()

    register_all_handlers(app=app, store=store, profile="manager", adapter=adapter, gateway=gateway, bot_user_id="U_BOT")

    assert "/meeting" in app.commands
    assert "hermes_meeting_open_new" in app.actions
    assert "hermes_meeting_refresh" in app.actions
    assert "hermes_meeting_new_meeting" in app.views
    assert "hermes_meeting_continue_input" in app.views
    action_keys = list(app.actions.keys())
    has_start = any(hasattr(key, "pattern") and "start" in key.pattern for key in action_keys if not isinstance(key, str))
    has_next = any(hasattr(key, "pattern") and "next" in key.pattern for key in action_keys if not isinstance(key, str))
    assert has_start and has_next
