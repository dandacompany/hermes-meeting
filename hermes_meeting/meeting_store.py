"""Meeting domain model + persistence (JSON, asyncio.Lock + atomic rename)."""

from __future__ import annotations

import asyncio
import json
import os
import shutil
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal


Status = Literal["setup", "active", "paused", "waiting", "ended", "expired", "cancelled"]
Phase = Literal["framing", "divergence", "critique", "synthesis", "decision"]
Mode = Literal["sequential", "parallel", "directed", "mixed"]
RoutingMode = Literal["auto", "manual"]
VoiceMode = Literal["text-only", "voice-summary", "voice-full", "hybrid"]
Language = Literal["en", "ko"]


class MeetingNotFoundError(LookupError):
    """Raised when a meeting id is not found in the store."""


class InvalidTransitionError(ValueError):
    """Raised when an FSM transition is rejected."""


class MeetingStoreCorruptedError(RuntimeError):
    """Raised when meetings.json is unreadable and no backup exists."""


_ALLOWED_TRANSITIONS: dict[Status, set[Status]] = {
    "setup": {"active", "cancelled", "expired"},
    "active": {"paused", "ended"},
    "paused": {"active", "ended"},
    "waiting": {"active", "ended"},
    "ended": set(),
    "expired": set(),
    "cancelled": set(),
}


@dataclass
class Meeting:
    id: str
    channel_id: str
    channel_name: str
    team_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime
    moderator_profile: str
    moderator_bot_user_id: str
    title: str
    goal: str
    participants: list[str]
    turns: int
    mode: Mode
    routing_mode: RoutingMode
    voice_mode: VoiceMode
    language: Language
    status: Status
    phase: Phase
    turn_count: int
    current_speaker: str | None
    pending_speakers: list[str]
    completed_speakers: list[str]
    last_event: str
    session_thread_id: str
    setup_draft_message: dict[str, str] | None
    ended_at: datetime | None
    final_summary: str | None

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        for key in ("created_at", "updated_at", "ended_at"):
            if d[key] is not None:
                d[key] = d[key].isoformat()
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Meeting":
        kwargs = dict(data)
        for key in ("created_at", "updated_at", "ended_at"):
            if kwargs.get(key):
                kwargs[key] = datetime.fromisoformat(kwargs[key])
        return cls(**kwargs)


class MeetingStore:
    SCHEMA_VERSION = 1

    def __init__(self, root: Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "meetings.json"
        self.bak_path = self.root / "meetings.json.bak"
        self._lock = asyncio.Lock()
        self._thread_index: dict[str, str] = {}
        self._load_initial()

    def _load_initial(self) -> None:
        if not self.path.exists():
            self._write_raw({"version": self.SCHEMA_VERSION, "meetings": {}, "current": {}})
            return
        try:
            data = self._read_raw()
            self._rebuild_thread_index(data)
        except json.JSONDecodeError:
            if self.bak_path.exists():
                shutil.copy(self.bak_path, self.path)
                data = self._read_raw()
                self._rebuild_thread_index(data)
            else:
                raise MeetingStoreCorruptedError(
                    f"{self.path} is corrupted and no backup exists. "
                    "Inspect manually before continuing."
                )

    def _read_raw(self) -> dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write_raw(self, data: dict[str, Any]) -> None:
        if self.path.exists():
            shutil.copy(self.path, self.bak_path)
        tmp = self.path.with_suffix(f".json.tmp.{os.getpid()}")
        tmp.write_text(
            json.dumps(data, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        os.replace(tmp, self.path)

    def _rebuild_thread_index(self, data: dict[str, Any]) -> None:
        self._thread_index = {
            m["session_thread_id"]: mid
            for mid, m in data.get("meetings", {}).items()
            if m.get("session_thread_id")
        }

    async def create(self, meeting: Meeting) -> None:
        async with self._lock:
            data = self._read_raw()
            if meeting.id in data["meetings"]:
                raise ValueError(f"Meeting {meeting.id} already exists")
            data["meetings"][meeting.id] = meeting.to_dict()
            self._write_raw(data)
            if meeting.session_thread_id:
                self._thread_index[meeting.session_thread_id] = meeting.id

    async def get(self, meeting_id: str) -> Meeting | None:
        data = self._read_raw()
        raw = data["meetings"].get(meeting_id)
        return Meeting.from_dict(raw) if raw else None

    async def list_active(self, channel_id: str | None = None) -> list[Meeting]:
        data = self._read_raw()
        actives = [
            Meeting.from_dict(m)
            for m in data["meetings"].values()
            if m["status"] in ("setup", "active", "paused", "waiting")
            and (channel_id is None or m["channel_id"] == channel_id)
        ]
        return sorted(actives, key=lambda m: m.created_at, reverse=True)

    async def list_recent_ended(self, channel_id: str, limit: int = 3) -> list[Meeting]:
        data = self._read_raw()
        endeds = [
            Meeting.from_dict(m)
            for m in data["meetings"].values()
            if m["status"] == "ended" and m["channel_id"] == channel_id
        ]
        endeds.sort(key=lambda m: m.ended_at or m.updated_at, reverse=True)
        return endeds[:limit]

    async def update(self, meeting_id: str, **fields: Any) -> Meeting:
        async with self._lock:
            data = self._read_raw()
            raw = data["meetings"].get(meeting_id)
            if raw is None:
                raise MeetingNotFoundError(meeting_id)
            for key, value in fields.items():
                raw[key] = value
            raw["updated_at"] = datetime.now(timezone.utc).isoformat()
            data["meetings"][meeting_id] = raw
            self._write_raw(data)
            self._rebuild_thread_index(data)
            return Meeting.from_dict(raw)

    async def transition(self, meeting_id: str, *, status: Status) -> Meeting:
        async with self._lock:
            data = self._read_raw()
            raw = data["meetings"].get(meeting_id)
            if raw is None:
                raise MeetingNotFoundError(meeting_id)
            current = raw["status"]
            if status not in _ALLOWED_TRANSITIONS.get(current, set()):
                raise InvalidTransitionError(f"{current} -> {status} not allowed")
            raw["status"] = status
            raw["updated_at"] = datetime.now(timezone.utc).isoformat()
            if status == "ended":
                raw["ended_at"] = raw["updated_at"]
            data["meetings"][meeting_id] = raw
            self._write_raw(data)
            self._rebuild_thread_index(data)
            return Meeting.from_dict(raw)

    async def find_by_session_thread(self, thread_id: str) -> Meeting | None:
        mid = self._thread_index.get(thread_id)
        return await self.get(mid) if mid else None

    async def get_active_in_channel(self, channel_id: str) -> Meeting | None:
        actives = await self.list_active(channel_id=channel_id)
        actives.sort(key=lambda m: (m.status != "active", -_ts(m.updated_at)))
        return actives[0] if actives else None


def _ts(dt: datetime) -> float:
    return dt.timestamp()
