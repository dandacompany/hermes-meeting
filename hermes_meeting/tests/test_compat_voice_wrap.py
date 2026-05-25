import sys
from unittest.mock import MagicMock, patch

from hermes_meeting._compat import _patch_send_voice_reply


class _Runner:
    async def _send_voice_reply(self, event, text):
        self._last_text = text


def test_wrap_replaces_method_and_marks(monkeypatch):
    fake_run = MagicMock()
    fake_run.GatewayRunner = _Runner
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(return_value=["<FILTERED>hello"])

    with patch.dict(sys.modules, {"gateway.run": fake_run, "hermes_cli.plugins": fake_plugins}):
        _patch_send_voice_reply()
        assert getattr(fake_run.GatewayRunner, "__hermes_meeting_patched_voice__", False) is True


async def test_wrapped_voice_passes_last_non_none_string(monkeypatch):
    fake_run = MagicMock()
    captured = {}

    class Runner:
        async def _send_voice_reply(self, event, text):
            captured["text"] = text

    fake_run.GatewayRunner = Runner
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(return_value=[None, "<F>hello", 123, "final"])

    with patch.dict(sys.modules, {"gateway.run": fake_run, "hermes_cli.plugins": fake_plugins}):
        _patch_send_voice_reply()
        inst = fake_run.GatewayRunner()
        await inst._send_voice_reply(event=MagicMock(), text="hello")
        assert captured["text"] == "final"


async def test_wrap_idempotent():
    fake_run = MagicMock()
    fake_run.GatewayRunner = _Runner
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(return_value=[])
    with patch.dict(sys.modules, {"gateway.run": fake_run, "hermes_cli.plugins": fake_plugins}):
        _patch_send_voice_reply()
        first_method = fake_run.GatewayRunner._send_voice_reply
        _patch_send_voice_reply()
        assert fake_run.GatewayRunner._send_voice_reply is first_method


async def test_wrap_fail_soft_on_filter_exception():
    fake_run = MagicMock()
    captured = {}

    class Runner:
        async def _send_voice_reply(self, event, text):
            captured["text"] = text

    fake_run.GatewayRunner = Runner
    fake_plugins = MagicMock()
    fake_plugins.invoke_hook = MagicMock(side_effect=RuntimeError("filter boom"))

    with patch.dict(sys.modules, {"gateway.run": fake_run, "hermes_cli.plugins": fake_plugins}):
        _patch_send_voice_reply()
        inst = fake_run.GatewayRunner()
        await inst._send_voice_reply(event=MagicMock(), text="original")
        assert captured["text"] == "original"
