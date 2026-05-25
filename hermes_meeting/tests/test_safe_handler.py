from unittest.mock import AsyncMock, MagicMock

from slack_sdk.errors import SlackApiError

from hermes_meeting.slack_handlers._base import safe_handler


async def test_safe_handler_passes_through_success():
    @safe_handler("test_handler")
    async def handler(ack, client, body):
        await ack()
        return "ok"

    ack = AsyncMock()
    client = MagicMock()
    body = {"channel": {"id": "C1"}, "user": {"id": "U1"}}
    await handler(ack, client, body)
    ack.assert_called_once()


async def test_safe_handler_catches_slack_api_error_and_sends_ephemeral(caplog):
    @safe_handler("test_handler")
    async def handler(ack, client, body):
        raise SlackApiError(message="boom", response={"error": "rate_limited"})

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"channel": {"id": "C1"}, "user": {"id": "U1"}}

    await handler(ack, client, body)
    assert client.chat_postEphemeral.called
    kwargs = client.chat_postEphemeral.call_args.kwargs
    assert kwargs["channel"] == "C1"
    assert "rate_limited" in kwargs["text"]


async def test_safe_handler_catches_generic_exception(caplog):
    @safe_handler("test_handler")
    async def handler(ack, client, body):
        raise RuntimeError("kaboom")

    ack = AsyncMock()
    client = MagicMock()
    client.chat_postEphemeral = AsyncMock()
    body = {"channel": {"id": "C1"}, "user": {"id": "U1"}}

    await handler(ack, client, body)
    assert "kaboom" in caplog.text or "test_handler" in caplog.text
