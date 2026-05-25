"""Verify Hermes API compatibility, then install monkey-patches if needed."""

from __future__ import annotations

import importlib
import inspect
import logging
import gc
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class PluginIncompatibleError(RuntimeError):
    """Raised when the host Hermes installation is not compatible with this plugin."""


@dataclass
class _CompatStatus:
    compatible: bool
    hermes_version: str
    bolt_version: str
    native_hooks_present: bool
    notes: list[str]


_MIN_HERMES = (0, 12, 0)
_MAX_HERMES_EXCLUSIVE = (0, 15, 0)


def _verify_hermes_api() -> _CompatStatus:
    notes: list[str] = []

    try:
        hermes_cli = importlib.import_module("hermes_cli")
        version = getattr(hermes_cli, "__version__", "0.0.0")
    except ImportError as error:
        raise PluginIncompatibleError(f"Cannot import hermes_cli: {error}") from error

    if not _version_in_range(version):
        raise PluginIncompatibleError(
            f"Hermes version {version} not in supported range "
            f"[>= {_v(_MIN_HERMES)}, < {_v(_MAX_HERMES_EXCLUSIVE)}). "
            "Update plugin: hermes plugins update hermes-meeting"
        )

    try:
        plugins_mod = importlib.import_module("hermes_cli.plugins")
        valid_hooks = getattr(plugins_mod, "VALID_HOOKS", None)
        if valid_hooks is None:
            raise AttributeError("VALID_HOOKS missing")
    except Exception as error:
        raise PluginIncompatibleError(f"hermes_cli.plugins.VALID_HOOKS unavailable: {error}") from error

    native_hooks_present = "on_slack_app_init" in valid_hooks and "transform_tts_text" in valid_hooks

    try:
        slack_mod = importlib.import_module("gateway.platforms.slack")
    except ImportError as error:
        raise PluginIncompatibleError(f"Cannot import gateway.platforms.slack: {error}") from error

    handler_cls = getattr(slack_mod, "AsyncSocketModeHandler", None)
    if handler_cls is None:
        raise PluginIncompatibleError(
            "gateway.platforms.slack.AsyncSocketModeHandler not found. Plugin update required."
        )

    try:
        sig = inspect.signature(handler_cls.__init__)
        params = list(sig.parameters)
        if not (params and params[0] == "self" and len(params) >= 3):
            raise ValueError(f"Unexpected signature: {sig}")
    except Exception as error:
        notes.append(f"AsyncSocketModeHandler signature inspect skipped: {error}")

    try:
        run_mod = importlib.import_module("gateway.run")
        runner_cls = getattr(run_mod, "GatewayRunner", None)
        if runner_cls is None or not hasattr(runner_cls, "_send_voice_reply"):
            raise PluginIncompatibleError("GatewayRunner._send_voice_reply missing")
    except PluginIncompatibleError:
        raise
    except Exception as error:
        raise PluginIncompatibleError(f"gateway.run inspection failed: {error}") from error

    try:
        bolt_mod = importlib.import_module("slack_bolt")
        bolt_version = getattr(getattr(bolt_mod, "version", bolt_mod), "__version__", "0.0.0")
    except Exception:
        bolt_version = "unknown"

    return _CompatStatus(
        compatible=True,
        hermes_version=version,
        bolt_version=bolt_version,
        native_hooks_present=native_hooks_present,
        notes=notes,
    )


def _version_in_range(version: str) -> bool:
    try:
        parts = tuple(int(part) for part in version.split(".")[:3])
        parts = parts + (0,) * (3 - len(parts))
    except Exception:
        return False
    return _MIN_HERMES <= parts < _MAX_HERMES_EXCLUSIVE


def _v(version_tuple: tuple[int, int, int]) -> str:
    return ".".join(str(part) for part in version_tuple)


_HANDLER_MARKER = "__hermes_meeting_patched_handler__"
_VOICE_MARKER = "__hermes_meeting_patched_voice__"


def _patch_async_socket_mode_handler() -> None:
    slack_mod = importlib.import_module("gateway.platforms.slack")
    if getattr(slack_mod, _HANDLER_MARKER, False):
        return

    original_handler = slack_mod.AsyncSocketModeHandler
    invoke_hook = _resolve_invoke_hook()

    class HermesMeetingHandler(original_handler):
        def __init__(self, app, app_token, *args, **kwargs):
            super().__init__(app, app_token, *args, **kwargs)
            try:
                adapter = _find_adapter_from_app(app)
                profile = getattr(adapter.config, "profile_name", None) if adapter else None
                web_clients = getattr(adapter, "_team_clients", {}) if adapter else {}
                bot_user_id = getattr(adapter, "_bot_user_id", "") if adapter else ""
                invoke_hook(
                    "on_slack_app_init",
                    app=app,
                    adapter=adapter,
                    profile=profile,
                    web_clients=web_clients,
                    bot_user_id=bot_user_id,
                )
            except Exception:
                logger.exception("hermes-meeting: failed to invoke on_slack_app_init")

    slack_mod.AsyncSocketModeHandler = HermesMeetingHandler
    setattr(slack_mod, _HANDLER_MARKER, True)
    logger.info("hermes-meeting: AsyncSocketModeHandler wrapped (monkey-patch active)")


def _resolve_invoke_hook():
    plugins_mod = importlib.import_module("hermes_cli.plugins")
    invoke_hook = getattr(plugins_mod, "invoke_hook", None)
    if invoke_hook is None:
        raise PluginIncompatibleError("hermes_cli.plugins.invoke_hook unavailable")
    return invoke_hook


def _find_adapter_from_app(app):
    test_adapter = getattr(app, "_hermes_meeting_test_adapter", None)
    if test_adapter is not None:
        return test_adapter
    for ref in gc.get_referrers(app):
        if hasattr(ref, "_app") and getattr(ref, "_app", None) is app:
            return ref
    return None


def _patch_send_voice_reply() -> None:
    run_mod = importlib.import_module("gateway.run")
    runner_cls = run_mod.GatewayRunner
    if getattr(runner_cls, _VOICE_MARKER, False):
        return

    original = runner_cls._send_voice_reply
    invoke_hook = _resolve_invoke_hook()

    async def patched(self, event, text):
        try:
            for result in invoke_hook("transform_tts_text", text=text, event=event):
                if isinstance(result, str):
                    text = result
        except Exception:
            logger.warning("transform_tts_text hook failed; using original text", exc_info=True)
        return await original(self, event, text)

    runner_cls._send_voice_reply = patched
    setattr(runner_cls, _VOICE_MARKER, True)
    logger.info("hermes-meeting: _send_voice_reply wrapped (monkey-patch active)")


def install_compat() -> _CompatStatus:
    status = _verify_hermes_api()
    if status.native_hooks_present:
        logger.info(
            "hermes-meeting: native hooks detected (Hermes %s), monkey-patch skipped",
            status.hermes_version,
        )
        return status

    plugins_mod = importlib.import_module("hermes_cli.plugins")
    plugins_mod.VALID_HOOKS.add("on_slack_app_init")
    plugins_mod.VALID_HOOKS.add("transform_tts_text")

    _patch_async_socket_mode_handler()
    _patch_send_voice_reply()

    logger.info(
        "hermes-meeting: monkey-patched (Hermes %s, Bolt %s)",
        status.hermes_version,
        status.bolt_version,
    )
    return status
