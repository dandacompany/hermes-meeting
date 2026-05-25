import sys
from unittest.mock import MagicMock, patch

from hermes_meeting._compat import _patch_async_socket_mode_handler


class _OriginalHandler:
    def __init__(self, app, app_token, *args, **kwargs):
        self.app = app
        self.app_token = app_token


def test_wrap_replaces_module_symbol(monkeypatch):
    fake_slack = MagicMock()
    fake_slack.AsyncSocketModeHandler = _OriginalHandler
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(return_value=[])
    with patch.dict(sys.modules, {"gateway.platforms.slack": fake_slack, "hermes_cli.plugins": fake_plugins}):
        _patch_async_socket_mode_handler()
        assert fake_slack.AsyncSocketModeHandler is not _OriginalHandler
        assert issubclass(fake_slack.AsyncSocketModeHandler, _OriginalHandler)
        assert getattr(fake_slack, "__hermes_meeting_patched_handler__", False) is True


def test_wrap_is_idempotent(monkeypatch):
    fake_slack = MagicMock()
    fake_slack.AsyncSocketModeHandler = _OriginalHandler
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(return_value=[])
    with patch.dict(sys.modules, {"gateway.platforms.slack": fake_slack, "hermes_cli.plugins": fake_plugins}):
        _patch_async_socket_mode_handler()
        cls_after_first = fake_slack.AsyncSocketModeHandler
        _patch_async_socket_mode_handler()
        assert fake_slack.AsyncSocketModeHandler is cls_after_first
        assert fake_slack.AsyncSocketModeHandler.__mro__.count(_OriginalHandler) == 1


def test_wrapped_handler_invokes_hook_on_init(monkeypatch):
    fake_slack = MagicMock()
    fake_slack.AsyncSocketModeHandler = _OriginalHandler
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(return_value=[])

    with patch.dict(sys.modules, {"gateway.platforms.slack": fake_slack, "hermes_cli.plugins": fake_plugins}):
        _patch_async_socket_mode_handler()
        app = MagicMock()
        adapter_stub = MagicMock()
        adapter_stub._bot_user_id = "U_BOT"
        adapter_stub.config.profile_name = "manager"
        adapter_stub._team_clients = {}
        app._hermes_meeting_test_adapter = adapter_stub

        fake_slack.AsyncSocketModeHandler(app, "xapp-test")

        fake_plugins.invoke_hook.assert_called_once()
        args, kwargs = fake_plugins.invoke_hook.call_args
        assert args == ("on_slack_app_init",)
        assert kwargs["app"] is app
        assert kwargs["adapter"] is adapter_stub
        assert kwargs["profile"] == "manager"
