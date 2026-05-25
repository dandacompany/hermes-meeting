"""Common handler decorator: exception isolation + i18n error messages."""

from __future__ import annotations

import functools
import logging
from collections.abc import Awaitable, Callable

from slack_sdk.errors import SlackApiError

from ..i18n import detect_lang, t

logger = logging.getLogger(__name__)


def safe_handler(name: str) -> Callable:
    def decorator(fn: Callable[..., Awaitable]):
        @functools.wraps(fn)
        async def wrapper(*args, **kwargs):
            client = kwargs.get("client") or (args[1] if len(args) > 1 else None) or _find(args, kwargs, "client")
            body = kwargs.get("body") or (args[2] if len(args) > 2 else None) or _find(args, kwargs, "body") or {}
            try:
                return await fn(*args, **kwargs)
            except SlackApiError as error:
                logger.warning("[%s] Slack API error: %s", name, error.response.get("error"))
                await _notify_ephemeral(client, body, code=error.response.get("error", "unknown"))
            except Exception:
                logger.exception("[%s] handler crashed", name)
                await _notify_ephemeral(client, body, code="internal_error")
            return None

        return wrapper

    return decorator


def _find(args, kwargs, key):
    if key in kwargs:
        return kwargs[key]
    for arg in args:
        if hasattr(arg, key):
            return getattr(arg, key)
    return None


async def _notify_ephemeral(client, body, *, code: str):
    if client is None:
        return
    channel = (body.get("channel") or {}).get("id")
    user = (body.get("user") or {}).get("id")
    if not channel or not user:
        return
    lang = detect_lang(slack_locale=(body.get("user") or {}).get("locale"))
    text = t("error.slack_api", lang=lang, code=code) if code != "internal_error" else t("error.generic", lang=lang)
    try:
        await client.chat_postEphemeral(channel=channel, user=user, text=text)
    except Exception:
        logger.exception("Failed to send ephemeral error notification")
