import sys
from unittest.mock import MagicMock, patch

import pytest

from hermes_meeting._compat import _CompatStatus, _verify_hermes_api, PluginIncompatibleError


def test_verify_passes_with_compatible_modules(monkeypatch):
    fake_cli = MagicMock()
    fake_cli.__version__ = "0.13.4"
    fake_cli_plugins = MagicMock()
    fake_cli_plugins.VALID_HOOKS = set()
    fake_slack = MagicMock()

    class _Handler:
        def __init__(self, app, app_token, *args, **kwargs):
            pass

    fake_slack.AsyncSocketModeHandler = _Handler
    fake_run = MagicMock()

    class _Runner:
        async def _send_voice_reply(self, event, text):
            pass

    fake_run.GatewayRunner = _Runner

    with patch.dict(sys.modules, {
        "hermes_cli": fake_cli,
        "hermes_cli.plugins": fake_cli_plugins,
        "gateway.platforms.slack": fake_slack,
        "gateway.run": fake_run,
        "slack_bolt": MagicMock(version=MagicMock(__version__="1.19.0")),
    }):
        status = _verify_hermes_api()
        assert isinstance(status, _CompatStatus)
        assert status.compatible


def test_verify_fails_on_hermes_too_old(monkeypatch):
    fake_cli = MagicMock()
    fake_cli.__version__ = "0.10.0"
    with patch.dict(sys.modules, {"hermes_cli": fake_cli}):
        with pytest.raises(PluginIncompatibleError, match="version"):
            _verify_hermes_api()


def test_verify_fails_on_missing_socket_mode_handler():
    fake_cli = MagicMock()
    fake_cli.__version__ = "0.13.4"
    fake_cli_plugins = MagicMock()
    fake_cli_plugins.VALID_HOOKS = set()
    fake_slack = MagicMock(spec=[])
    with patch.dict(sys.modules, {
        "hermes_cli": fake_cli,
        "hermes_cli.plugins": fake_cli_plugins,
        "gateway.platforms.slack": fake_slack,
    }):
        with pytest.raises(PluginIncompatibleError, match="AsyncSocketModeHandler"):
            _verify_hermes_api()
