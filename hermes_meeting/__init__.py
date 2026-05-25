"""Hermes Meeting plugin entry point."""

from __future__ import annotations

import logging
from pathlib import Path

from . import _compat
from .meeting_store import MeetingStore
from .session_routing import make_router
from .slack_handlers import register_all_handlers
from .tts_filter import filter_tts_text

logger = logging.getLogger(__name__)

__version__ = "2.0.0"


def register(ctx) -> None:
    """Plugin registration entry point."""
    _compat.install_compat()

    state_root = _resolve_state_dir(ctx)
    store = MeetingStore(root=state_root)

    ctx.register_hook("pre_gateway_dispatch", make_router(store))
    ctx.register_hook("transform_tts_text", _make_tts_filter())
    ctx.register_hook("on_slack_app_init", _make_app_init(store))

    logger.info("hermes-meeting %s registered (state: %s)", __version__, state_root)


def _resolve_state_dir(ctx) -> Path:
    base = getattr(ctx, "state_dir", None)
    if base is None:
        base = Path.home() / ".hermes" / "state"
    return Path(base) / "hermes-meeting"


def _make_tts_filter():
    def _hook(*, text, event, **_extra):
        return filter_tts_text(text)

    return _hook


def _make_app_init(store: MeetingStore):
    def _hook(*, app, adapter, profile, web_clients, bot_user_id, **_extra):
        gateway = _resolve_gateway(adapter)
        register_all_handlers(
            app=app,
            store=store,
            profile=profile,
            adapter=adapter,
            gateway=gateway,
            bot_user_id=bot_user_id,
        )

    return _hook


def _resolve_gateway(adapter):
    return getattr(adapter, "_gateway", None) or getattr(adapter, "gateway", None)


__all__ = ["register", "__version__"]
