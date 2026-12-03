"""Small durable JSON store backing the mock Gmail-style MCP server."""

from __future__ import annotations

import json
import threading
import uuid
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parents[1]
SEED_PATH = HERE / "data" / "mail_seed.json"
STATE_PATH = HERE / "data" / "mail_state.json"
_LOCK = threading.RLock()


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(data: dict[str, Any]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = STATE_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(STATE_PATH)


def reset() -> dict[str, int]:
    with _LOCK:
        data = deepcopy(_read(SEED_PATH))
        _write(data)
        return {"messages": len(data["messages"]), "drafts": len(data["drafts"])}


def load() -> dict[str, Any]:
    with _LOCK:
        if not STATE_PATH.exists():
            reset()
        return _read(STATE_PATH)


def list_messages(*, unread_only: bool = False, query: str | None = None) -> list[dict[str, Any]]:
    data = load()
    messages = data["messages"]
    if unread_only:
        messages = [message for message in messages if not message.get("read", False)]
    if query:
        needle = query.casefold()
        messages = [
            message
            for message in messages
            if needle
            in " ".join(
                str(message.get(field, "")) for field in ("from", "subject", "body")
            ).casefold()
        ]
    return [
        {key: message[key] for key in ("id", "from", "to", "subject", "received_at", "read")}
        for message in messages
    ]


def read_message(message_id: str, *, mark_read: bool = True) -> dict[str, Any]:
    with _LOCK:
        data = load()
        for message in data["messages"]:
            if message["id"] == message_id:
                if mark_read and not message.get("read", False):
                    message["read"] = True
                    _write(data)
                return deepcopy(message)
    raise KeyError(f"Message {message_id!r} was not found")


def create_draft(*, to: str, subject: str, body: str, in_reply_to: str | None) -> dict[str, Any]:
    if "@" not in to:
        raise ValueError("Draft recipient must be a valid email address")
    if not subject.strip() or not body.strip():
        raise ValueError("Draft subject and body are required")
    with _LOCK:
        data = load()
        if in_reply_to and not any(message["id"] == in_reply_to for message in data["messages"]):
            raise KeyError(f"Reply message {in_reply_to!r} was not found")
        draft = {
            "id": f"draft-{uuid.uuid4().hex[:10]}",
            "to": to.strip(),
            "subject": subject.strip(),
            "body": body.strip(),
            "in_reply_to": in_reply_to,
            "created_at": datetime.now(UTC).isoformat(),
            "status": "draft",
        }
        data["drafts"].append(draft)
        _write(data)
        return deepcopy(draft)


def list_drafts() -> list[dict[str, Any]]:
    return deepcopy(load()["drafts"])
