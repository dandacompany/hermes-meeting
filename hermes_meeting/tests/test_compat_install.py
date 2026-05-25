import sys
from unittest.mock import MagicMock, patch

from hermes_meeting._compat import install_compat


def test_install_compat_no_op_when_native_hooks_present(monkeypatch):
    fake_cli = MagicMock()
    fake_cli.__version__ = "0.13.4"
    fake_plugins = MagicMock()
    fake_plugins.VALID_HOOKS = {"on_slack_app_init", "transform_tts_text"}
    fake_slack = MagicMock()

    class Handler:
        def __init__(self, app, token, *args, **kwargs):
            pass

    fake_slack.AsyncSocketModeHandler = Handler
    fake_run = MagicMock()

    class Runner:
        async def _send_voice_reply(self, event, text):
            pass

    fake_run.GatewayRunner = Runner

    with patch.dict(sys.modules, {
        "hermes_cli": fake_cli,
        "hermes_cli.plugins": fake_plugins,
        "gateway.platforms.slack": fake_slack,
        "gateway.run": fake_run,
    }):
        install_compat()
        assert not getattr(fake_slack, "__hermes_meeting_patched_handler__", False)
        assert not getattr(fake_run.GatewayRunner, "__hermes_meeting_patched_voice__", False)


def test_install_compat_applies_when_no_native_hooks(monkeypatch):
    fake_cli = MagicMock()
    fake_cli.__version__ = "0.13.4"
    fake_plugins = MagicMock()
    fake_plugins.VALID_HOOKS = set()
    fake_plugins.invoke_hook = MagicMock(return_value=[])
    fake_slack = MagicMock()

    class Handler:
        def __init__(self, app, token, *args, **kwargs):
            pass

    fake_slack.AsyncSocketModeHandler = Handler
    fake_run = MagicMock()

    class Runner:
        async def _send_voice_reply(self, event, text):
            pass

    fake_run.GatewayRunner = Runner

    with patch.dict(sys.modules, {
        "hermes_cli": fake_cli,
        "hermes_cli.plugins": fake_plugins,
        "gateway.platforms.slack": fake_slack,
        "gateway.run": fake_run,
    }):
        install_compat()
        assert "on_slack_app_init" in fake_plugins.VALID_HOOKS
        assert "transform_tts_text" in fake_plugins.VALID_HOOKS
        assert getattr(fake_slack, "__hermes_meeting_patched_handler__", False)
        assert getattr(fake_run.GatewayRunner, "__hermes_meeting_patched_voice__", False)
