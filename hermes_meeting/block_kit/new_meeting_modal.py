"""Block Kit modal for creating a new meeting."""

from __future__ import annotations

from ..i18n import Lang, t


_DEFAULT_PARTICIPANT_OPTIONS = [
    ("contents", "Contents"),
    ("family", "Family"),
    ("economy", "Economy"),
    ("critic", "Critic"),
]


def build_new_meeting_modal(
    *,
    channel_id: str,
    lang: Lang = "en",
    participant_options: list[tuple[str, str]] | None = None,
) -> dict:
    parts = participant_options or _DEFAULT_PARTICIPANT_OPTIONS
    return {
        "type": "modal",
        "callback_id": "hermes_meeting_new_meeting",
        "private_metadata": channel_id,
        "title": {"type": "plain_text", "text": t("modal.new.title", lang=lang)},
        "submit": {"type": "plain_text", "text": t("modal.new.submit", lang=lang)},
        "close": {"type": "plain_text", "text": t("btn.cancel", lang=lang)},
        "blocks": [
            _input("title", t("modal.new.field.title", lang=lang), {"type": "plain_text_input", "action_id": "v"}),
            _input(
                "goal",
                t("modal.new.field.goal", lang=lang),
                {"type": "plain_text_input", "action_id": "v", "multiline": True},
            ),
            _input(
                "participants",
                t("modal.new.field.parts", lang=lang),
                {
                    "type": "multi_static_select",
                    "action_id": "v",
                    "options": [_opt(value, label) for value, label in parts],
                },
            ),
            _input(
                "turns",
                t("modal.new.field.turns", lang=lang),
                {
                    "type": "number_input",
                    "action_id": "v",
                    "is_decimal_allowed": False,
                    "min_value": "1",
                    "max_value": "20",
                    "initial_value": "6",
                },
            ),
            _input(
                "mode",
                t("modal.new.field.mode", lang=lang),
                {
                    "type": "static_select",
                    "action_id": "v",
                    "initial_option": _opt("sequential", "sequential"),
                    "options": [_opt(value, value) for value in ("sequential", "parallel", "directed", "mixed")],
                },
            ),
            _input(
                "routing",
                t("modal.new.field.routing", lang=lang),
                {
                    "type": "radio_buttons",
                    "action_id": "v",
                    "initial_option": _opt("auto", t("opt.routing.auto", lang=lang)),
                    "options": [
                        _opt("auto", t("opt.routing.auto", lang=lang)),
                        _opt("manual", t("opt.routing.manual", lang=lang)),
                    ],
                },
            ),
            _input(
                "voice",
                t("modal.new.field.voice", lang=lang),
                {
                    "type": "static_select",
                    "action_id": "v",
                    "initial_option": _opt("text-only", "text-only"),
                    "options": [_opt(value, value) for value in ("text-only", "voice-summary", "voice-full", "hybrid")],
                },
            ),
            _input(
                "language",
                t("modal.new.field.language", lang=lang),
                {
                    "type": "static_select",
                    "action_id": "v",
                    "initial_option": _opt(lang, t(f"opt.lang.{lang}", lang=lang)),
                    "options": [_opt("en", t("opt.lang.en", lang=lang)), _opt("ko", t("opt.lang.ko", lang=lang))],
                },
            ),
        ],
    }


def _input(block_id: str, label: str, element: dict) -> dict:
    return {
        "type": "input",
        "block_id": block_id,
        "label": {"type": "plain_text", "text": label},
        "element": element,
    }


def _opt(value: str, label: str) -> dict:
    return {"text": {"type": "plain_text", "text": label}, "value": value}
