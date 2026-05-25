from hermes_meeting.prompts import (
    INJECTION_MARKER_RE,
    build_final_prompt,
    build_route_prompt,
    build_start_prompt,
    build_start_prompt_manual,
)
from hermes_meeting.tests.test_meeting_store import _sample_meeting


def test_start_prompt_contains_marker_and_meeting_id():
    m = _sample_meeting(id="M-X", routing_mode="auto", language="en")
    text = build_start_prompt(m)
    assert INJECTION_MARKER_RE.search(text), "Should contain injection marker"
    assert "M-X" in text
    assert "auto" in text.lower() or "automatic" in text.lower()


def test_start_prompt_manual_instructs_no_mention():
    m = _sample_meeting(id="M-X", routing_mode="manual", language="en")
    text = build_start_prompt_manual(m)
    assert INJECTION_MARKER_RE.search(text)
    assert "do not mention" in text.lower() or "no mention" in text.lower()


def test_start_prompt_korean():
    m = _sample_meeting(id="M-X", routing_mode="auto", language="ko")
    text = build_start_prompt(m)
    assert "회의" in text


def test_route_prompt_specifies_next_profile():
    m = _sample_meeting(id="M-X", language="en")
    text = build_route_prompt(m, next_profile="contents")
    assert "contents" in text.lower()
    assert INJECTION_MARKER_RE.search(text)


def test_final_prompt_requests_synthesis():
    m = _sample_meeting(id="M-X", language="en")
    text = build_final_prompt(m)
    assert INJECTION_MARKER_RE.search(text)
    assert "end" in text.lower() or "synthesis" in text.lower() or "final" in text.lower()


def test_injection_marker_format():
    m = _sample_meeting(id="M-XYZ")
    text = build_start_prompt(m)
    matches = INJECTION_MARKER_RE.findall(text)
    assert len(matches) == 1
    assert "M-XYZ" in matches[0]
