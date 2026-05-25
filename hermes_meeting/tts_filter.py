"""Strip meeting metadata from TTS-bound text."""

from __future__ import annotations

import re


_META_KEY_RE = re.compile(
    r"^\s*(?:round|next|speaker_done|handoff|topic|mode|voice|stage|request|"
    r"id|status|phase|turns|current_speaker|pending|completed|last_event|"
    r"주제|모드|음성|발언턴|단계|다음\s*발언자|요청)"
    r"\s*[:：]\s*",
    re.IGNORECASE,
)
_MENTION_RE = re.compile(r"<@[A-Z0-9]+>")
_TTS_BLOCK_RE = re.compile(r"\[TTS\]\s*\n(.*?)\n\s*\[/TTS\]", re.DOTALL)
_MEETING_BLOCK_RE = re.compile(r"\[MEETING\].*?\[/MEETING\]", re.DOTALL)
_PARALLEL_DONE_RE = re.compile(r"^\s*\[PARALLEL-DONE\]\s*$", re.MULTILINE)


def filter_tts_text(text: str | None) -> str:
    if not text:
        return ""

    tts_match = _TTS_BLOCK_RE.search(text)
    if tts_match:
        return tts_match.group(1).strip()

    text = _MEETING_BLOCK_RE.sub("", text)
    text = _PARALLEL_DONE_RE.sub("", text)

    kept: list[str] = []
    for line in text.splitlines():
        if _META_KEY_RE.match(line):
            continue
        cleaned = _MENTION_RE.sub("", line).strip()
        if cleaned or (kept and kept[-1] != ""):
            kept.append(cleaned)

    while kept and not kept[-1]:
        kept.pop()

    return "\n".join(kept).strip()
