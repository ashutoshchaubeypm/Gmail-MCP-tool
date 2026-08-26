from typing import Protocol

from app.models import EmailCandidate, SafetyDecision


class AmbiguousEmailClassifier(Protocol):
    """Optional extension point for a future LLM classifier."""

    def classify(self, candidate: EmailCandidate) -> SafetyDecision: ...


class NoOpClassifier:
    """Keeps ambiguous messages in review; never broadens deletion authority."""

    def classify(self, candidate: EmailCandidate) -> SafetyDecision:
        return SafetyDecision.REVIEW

