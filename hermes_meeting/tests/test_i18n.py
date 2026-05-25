from hermes_meeting.i18n import STRINGS, detect_lang, t


def test_t_returns_english_by_default():
    assert t("btn.start") == "Start"


def test_t_returns_korean_when_lang_ko():
    assert t("btn.start", lang="ko") == "시작"


def test_t_falls_back_to_english_for_missing_lang():
    assert t("btn.start", lang="fr") == "Start"


def test_t_falls_back_to_english_for_missing_key_in_lang():
    assert t("non.existent.key", lang="ko") == t("non.existent.key", lang="en")


def test_t_supports_format_args():
    assert t("btn.next", lang="en", profile="Contents") == "Next: Contents"
    assert t("btn.next", lang="ko", profile="Contents") == "다음: Contents"


def test_strings_table_has_required_keys():
    required = {
        "main_panel.header", "main_panel.subtitle",
        "btn.new_meeting", "btn.refresh", "btn.start", "btn.continue",
        "btn.next", "btn.end", "btn.cancel",
        "modal.new.title", "modal.new.field.title", "modal.new.field.goal",
        "modal.new.field.parts", "modal.new.field.turns", "modal.new.field.mode",
        "modal.new.field.routing", "modal.new.field.voice", "modal.new.field.language",
        "setup_draft.header", "setup_draft.instructions",
        "error.slack_api", "error.generic", "error.meeting_already_started",
    }
    en_keys = set(STRINGS["en"].keys())
    missing = required - en_keys
    assert not missing, f"Missing en strings: {missing}"


def test_detect_lang_from_slack_locale():
    assert detect_lang(slack_locale="ko-KR") == "ko"
    assert detect_lang(slack_locale="en-US") == "en"
    assert detect_lang(slack_locale=None) == "en"
    assert detect_lang(slack_locale="ja-JP") == "en"
