from unittest.mock import MagicMock

from hermes_meeting import register


def test_register_installs_compat_and_hooks(tmp_path, monkeypatch):
    ctx = MagicMock()
    ctx.state_dir = tmp_path
    hook_calls = []

    def record_hook(name, callback):
        hook_calls.append(name)

    ctx.register_hook = record_hook

    with monkeypatch.context() as patcher:
        patcher.setattr("hermes_meeting._compat.install_compat", MagicMock(return_value=None))
        register(ctx)

    assert "pre_gateway_dispatch" in hook_calls
    assert "transform_tts_text" in hook_calls
    assert "on_slack_app_init" in hook_calls
