import pytest

from app import mcp_server


def reviewed_candidate(decision="safe"):
    return {
        "id": "message-1",
        "subject": "Old newsletter",
        "sender": "news@example.com",
        "decision": decision,
        "reasons": ["Promotion category"],
    }


def test_trash_requires_explicit_confirmation(monkeypatch):
    mcp_server._reviewed["message-1"] = reviewed_candidate()
    monkeypatch.setattr(mcp_server, "move_to_trash", lambda *_: pytest.fail("must not trash"))
    result = mcp_server.move_message_to_trash("message-1", confirmed=False)
    assert result["status"] == "confirmation_required"


def test_protected_candidate_cannot_be_trashed(monkeypatch):
    mcp_server._reviewed["message-1"] = reviewed_candidate("protected")
    monkeypatch.setattr(mcp_server, "move_to_trash", lambda *_: pytest.fail("must not trash"))
    with pytest.raises(PermissionError):
        mcp_server.move_message_to_trash("message-1", confirmed=True)
