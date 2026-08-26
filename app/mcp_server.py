"""MCP server for measurable Google storage monitoring and safe Gmail cleanup."""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from mcp.server.fastmcp import FastMCP

from app.services.gmail import discover_candidates, move_to_trash
from app.services.google import SCOPES, drive_service, gmail_service
from app.services.quota import get_storage_quota as read_storage_quota

mcp = FastMCP(
    "gmail-mcp-tool",
    instructions=(
        "Focus on Google storage monitoring and review-first Gmail cleanup, not general inbox assistance. "
        "Check quota or scan freely. Before moving mail to Trash, present the exact candidate, explain "
        "its deterministic safety decision, and obtain explicit user confirmation. Never claim Trash is "
        "permanent deletion."
    ),
)

_reviewed: dict[str, dict] = {}


def _token_path() -> Path:
    return Path(os.getenv("GOOGLE_TOKEN_FILE", "work/google-token.json"))


def _credentials() -> Credentials:
    path = _token_path()
    if not path.exists():
        raise RuntimeError("Google is not connected. Run: python -m app.auth_cli")
    credentials = Credentials.from_authorized_user_file(str(path), SCOPES)
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        path.write_text(credentials.to_json(), encoding="utf-8")
    if not credentials.valid:
        raise RuntimeError("Google authorization is invalid. Run: python -m app.auth_cli")
    return credentials


@mcp.tool()
def get_storage_quota() -> dict:
    """Get current shared Google storage usage, limit, free space, and percent used."""
    return get_storage_quota_data()


def get_storage_quota_data() -> dict:
    return read_storage_quota(drive_service(_credentials()))


@mcp.tool()
def scan_cleanup_candidates(limit_per_query: int = 25) -> dict:
    """Find large, old Gmail candidates ranked by sizeEstimate and deterministic safety rules. Read-only."""
    safe_limit = max(1, min(limit_per_query, 50))
    found = discover_candidates(gmail_service(_credentials()), safe_limit)
    _reviewed.clear()
    _reviewed.update({candidate.id: candidate.as_dict() for candidate in found})
    total = sum(candidate.size_bytes for candidate in found)
    return {
        "candidate_count": len(found),
        "potential_recovery_mb": round(total / 1_048_576, 2),
        "candidates": [candidate.as_dict() for candidate in found],
        "note": "These are review candidates only. No messages were modified.",
    }


@mcp.tool()
def get_candidate_details(message_id: str) -> dict:
    """Return a candidate from the latest scan, including its safety decision and reasons."""
    candidate = _reviewed.get(message_id)
    if not candidate:
        raise ValueError("Candidate not found in the latest scan. Scan again first.")
    return candidate


@mcp.tool()
def move_message_to_trash(message_id: str, confirmed: bool = False) -> dict:
    """Move one reviewed, non-protected candidate to Gmail Trash after explicit user confirmation."""
    candidate = _reviewed.get(message_id)
    if not candidate:
        raise ValueError("Message is not in the latest reviewed scan.")
    if candidate["decision"] == "protected":
        raise PermissionError("Protected messages cannot be moved by this plugin.")
    if not confirmed:
        return {
            "status": "confirmation_required",
            "candidate": candidate,
            "message": "Ask the user to explicitly confirm moving this exact message to Trash.",
        }
    move_to_trash(gmail_service(_credentials()), message_id)
    _reviewed.pop(message_id, None)
    return {
        "status": "moved_to_trash",
        "message_id": message_id,
        "subject": candidate["subject"],
        "reversible": True,
        "note": "The message was moved to Gmail Trash; it was not permanently deleted.",
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
