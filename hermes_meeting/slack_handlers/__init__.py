"""All Slack Bolt handlers registered via on_slack_app_init."""

from __future__ import annotations

from ..meeting_store import MeetingStore
from .action_cancel_setup import register_action_cancel_setup
from .action_continue import register_action_continue
from .action_end import register_action_end
from .action_next_speaker import register_action_next_speaker
from .action_refresh import register_action_refresh
from .action_start import register_action_start
from .open_new import register_open_new
from .slash_meeting import register_slash_meeting
from .view_new_meeting import register_view_new_meeting


def register_all_handlers(
    *,
    app,
    store: MeetingStore,
    profile: str | None,
    adapter,
    gateway,
    bot_user_id: str,
) -> None:
    register_slash_meeting(app=app, store=store, profile=profile)
    register_open_new(app=app, store=store, profile=profile)
    register_view_new_meeting(app=app, store=store, profile=profile, bot_user_id=bot_user_id)
    register_action_start(app=app, store=store, profile=profile, adapter=adapter, gateway=gateway)
    register_action_next_speaker(app=app, store=store, profile=profile, adapter=adapter, gateway=gateway)
    register_action_continue(app=app, store=store, profile=profile, adapter=adapter, gateway=gateway)
    register_action_end(app=app, store=store, profile=profile, adapter=adapter, gateway=gateway)
    register_action_refresh(app=app, store=store, profile=profile)
    register_action_cancel_setup(app=app, store=store, profile=profile)


__all__ = ["register_all_handlers"]
