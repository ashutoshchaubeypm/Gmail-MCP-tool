from dataclasses import dataclass, field
from enum import Enum


class SafetyDecision(str, Enum):
    SAFE = "safe"
    REVIEW = "review"
    PROTECTED = "protected"


@dataclass
class EmailCandidate:
    id: str
    thread_id: str
    subject: str
    sender: str
    received: str
    size_bytes: int
    label_ids: list[str] = field(default_factory=list)
    query_source: str = ""
    decision: SafetyDecision = SafetyDecision.REVIEW
    score: int = 0
    reasons: list[str] = field(default_factory=list)

    @property
    def size_mb(self) -> float:
        return round(self.size_bytes / 1_048_576, 2)

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "thread_id": self.thread_id,
            "subject": self.subject,
            "sender": self.sender,
            "received": self.received,
            "size_bytes": self.size_bytes,
            "size_mb": self.size_mb,
            "label_ids": self.label_ids,
            "query_source": self.query_source,
            "decision": self.decision.value,
            "score": self.score,
            "reasons": self.reasons,
        }

