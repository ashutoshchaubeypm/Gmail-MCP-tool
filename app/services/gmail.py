from email.utils import parsedate_to_datetime

from app.models import EmailCandidate
from app.services.rules import apply_rules

DISCOVERY_QUERIES = [
    ("larger:10M older_than:6m", "older:large"),
    ("category:promotions older_than:6m larger:1M", "older:promotions"),
    ("category:social older_than:1y larger:1M", "older:social"),
]


def _header(headers: list[dict], name: str) -> str:
    return next((h.get("value", "") for h in headers if h.get("name", "").lower() == name.lower()), "")


def discover_candidates(gmail, limit_per_query: int = 25) -> list[EmailCandidate]:
    candidates: dict[str, EmailCandidate] = {}
    for query, source in DISCOVERY_QUERIES:
        result = gmail.users().messages().list(
            userId="me", q=query, maxResults=limit_per_query
        ).execute()
        for item in result.get("messages", []):
            if item["id"] in candidates:
                continue
            message = gmail.users().messages().get(
                userId="me", id=item["id"], format="metadata",
                metadataHeaders=["Subject", "From", "Date"],
            ).execute()
            payload = message.get("payload", {})
            headers = payload.get("headers", [])
            raw_date = _header(headers, "Date")
            try:
                received = parsedate_to_datetime(raw_date).date().isoformat()
            except (TypeError, ValueError, OverflowError):
                received = raw_date
            candidate = EmailCandidate(
                id=message["id"],
                thread_id=message.get("threadId", ""),
                subject=_header(headers, "Subject") or "(no subject)",
                sender=_header(headers, "From"),
                received=received,
                size_bytes=int(message.get("sizeEstimate", 0)),
                label_ids=message.get("labelIds", []),
                query_source=source,
            )
            candidates[candidate.id] = apply_rules(candidate)
    return sorted(candidates.values(), key=lambda c: (c.score, c.size_bytes), reverse=True)


def move_to_trash(gmail, message_id: str) -> None:
    gmail.users().messages().trash(userId="me", id=message_id).execute()

