"""Verify Hermes API compatibility, then install monkey-patches if needed."""

from __future__ import annotations

import importlib
import inspect
import logging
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
