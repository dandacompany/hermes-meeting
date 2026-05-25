import pytest

from hermes_meeting.tts_filter import filter_tts_text


@pytest.mark.parametrize("input_text,expected", [
    ("[MEETING]\nid: M-X\nstatus: active\n[/MEETING]\n안녕하세요", "안녕하세요"),
    ("의견 정리: ROI 기준\nhandoff: @Manager", "의견 정리: ROI 기준"),
    ("round: 3\nnext: contents\n핵심은 콘텐츠 훅", "핵심은 콘텐츠 훅"),
    ("<@U123ABC> 답변 부탁드립니다", "답변 부탁드립니다"),
    ("Family 관점:\n사용자 부담\n[PARALLEL-DONE]", "Family 관점:\n사용자 부담"),
    ("[TTS]\n핵심 한 문장\n[/TTS]\nhandoff: @Manager", "핵심 한 문장"),
    ("[MEETING]\nid: M-X\n[/MEETING]\nhandoff: @Mgr", ""),
    ("긴 본문...\n음성 요약: ROI 우선 검토", "긴 본문...\n음성 요약: ROI 우선 검토"),
])
def test_filter_shapes(input_text, expected):
    out = filter_tts_text(input_text)
    assert out.strip() == expected.strip()


def test_filter_empty_input():
    assert filter_tts_text("") == ""
    assert filter_tts_text(None) == ""


def test_filter_preserves_blank_paragraphs_modestly():
    text = "첫 문단\n\n둘째 문단"
    out = filter_tts_text(text)
    assert "첫 문단" in out
    assert "둘째 문단" in out
