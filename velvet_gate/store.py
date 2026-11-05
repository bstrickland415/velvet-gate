"""In-memory conversations + JSON regulars + kill switches (ADR-006)."""

from __future__ import annotations

import json
import os
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Optional

from velvet_gate.models import Message


class ConversationStore:
    """Short-term memory: last N messages per conversation (default 8)."""

    def __init__(self, window: int = 8) -> None:
        self.window = window
        self._history: dict[str, list[Message]] = defaultdict(list)
        self._meta: dict[str, dict[str, Any]] = {}

    def get_history(self, conversation_id: str) -> list[Message]:
        return list(self._history.get(conversation_id, []))

    def append(self, conversation_id: str, message: Message) -> None:
        buf = self._history[conversation_id]
        buf.append(message)
        while len(buf) > self.window:
            buf.pop(0)

    def list_conversations(self) -> list[dict[str, Any]]:
        return [
            {
                "conversation_id": cid,
                "message_count": len(msgs),
                "last_message": msgs[-1].content[:80] if msgs else "",
            }
            for cid, msgs in self._history.items()
        ]


class RegularsStore:
    """Long-term regulars: JSON file, atomic writes. Tolerant load."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self._data: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        try:
            if self.path.is_file():
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self._data = loaded
        except (OSError, json.JSONDecodeError):
            self._data = {}

    def is_regular(self, user_id: str) -> bool:
        return user_id in self._data

    def get(self, user_id: str) -> Optional[dict[str, Any]]:
        return self._data.get(user_id)

    def record(self, user_id: str, *, score: int, tier: str) -> None:
        entry = self._data.get(user_id, {})
        entry["score"] = max(score, int(entry.get("score", 0)))
        entry["tier"] = tier
        entry["message_count"] = int(entry.get("message_count", 0)) + 1
        self._data[user_id] = entry
        self._save()

    def _save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(
                dir=str(self.path.parent), suffix=".tmp"
            )
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    json.dump(self._data, fh, indent=2)
                os.replace(tmp, self.path)
            finally:
                if os.path.exists(tmp):
                    os.unlink(tmp)
        except OSError:
            pass


class KillSwitchStore:
    """Three levels: global | channel | conversation. In-memory + JSON file."""

    LEVELS = ("global", "channel", "conversation")

    def __init__(self, path: Optional[Path | str] = None) -> None:
        self.path = Path(path) if path else None
        self._flags: dict[str, set[str]] = {level: set() for level in self.LEVELS}
        self._load()

    def _load(self) -> None:
        if self.path is None:
            return
        try:
            if self.path.is_file():
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    for level in self.LEVELS:
                        values = data.get(level, [])
                        if isinstance(values, list):
                            self._flags[level] = set(str(v) for v in values)
        except (OSError, json.JSONDecodeError):
            pass

    def is_on(self, level: str, key: str = "") -> bool:
        return key in self._flags.get(level, set()) or (level == "global" and "on" in self._flags.get(level, set()))

    def set(self, level: str, key: str, on: bool) -> None:
        if level not in self.LEVELS:
            return
        if on:
            self._flags[level].add(key)
        else:
            self._flags[level].discard(key)
        self._save()

    def _save(self) -> None:
        if self.path is None:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps({k: sorted(v) for k, v in self._flags.items()}, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass


class Stores:
    """Bundle of all stores + audit path + alert dedupe set."""

    def __init__(self, *, config: Optional[Any] = None, data_dir: Optional[Path | str] = None) -> None:
        if data_dir is not None:
            base = Path(data_dir)
        elif config is not None:
            base = Path(config.data_dir)
        else:
            base = Path("data")
        self.conversations = ConversationStore()
        self.regulars = RegularsStore(base / "regulars.json")
        self.kill_switches = KillSwitchStore(base / "kill_switches.json")
        self.audit_path = base / "audit.jsonl"
        self._alerted_high: set[str] = set()

    def already_alerted_high(self, conversation_id: str) -> bool:
        return conversation_id in self._alerted_high

    def mark_alerted_high(self, conversation_id: str) -> None:
        self._alerted_high.add(conversation_id)


def already_alerted_high(store: Stores, conversation_id: str) -> bool:
    return store.already_alerted_high(conversation_id)


def mark_alerted_high(store: Stores, conversation_id: str) -> None:
    store.mark_alerted_high(conversation_id)
