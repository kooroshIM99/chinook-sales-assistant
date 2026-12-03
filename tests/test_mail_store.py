from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest


def _load_mail_store():
    path = Path(__file__).resolve().parents[1] / "mcp" / "mail_store.py"
    spec = importlib.util.spec_from_file_location("mock_mail_store", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_mail_store_reset_read_and_draft(tmp_path, monkeypatch) -> None:
    store = _load_mail_store()
    monkeypatch.setattr(store, "STATE_PATH", tmp_path / "mail_state.json")

    assert store.reset() == {"messages": 3, "drafts": 0}
    unread = store.list_messages(unread_only=True, query="RFQ")
    assert [message["id"] for message in unread] == ["msg-rfq-luis-001"]

    message = store.read_message("msg-rfq-luis-001")
    assert "55 tracks" in message["body"]
    assert not store.list_messages(unread_only=True, query="RFQ")

    draft = store.create_draft(
        to="luisg@embraer.com.br",
        subject="Re: RFQ",
        body="Draft quote",
        in_reply_to="msg-rfq-luis-001",
    )
    assert draft["status"] == "draft"
    assert len(store.list_drafts()) == 1


def test_mail_store_rejects_unknown_reply_target(tmp_path, monkeypatch) -> None:
    store = _load_mail_store()
    monkeypatch.setattr(store, "STATE_PATH", tmp_path / "mail_state.json")
    store.reset()
    with pytest.raises(KeyError):
        store.create_draft(
            to="person@example.com",
            subject="Re: missing",
            body="No source",
            in_reply_to="missing-message",
        )
