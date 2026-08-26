from dataclasses import dataclass

from app.models import EmailCandidate, SafetyDecision


@dataclass(frozen=True)
class RuleResult:
    decision: SafetyDecision
    score: int
    reasons: list[str]


PROTECTED_LABELS = {"STARRED", "IMPORTANT", "SENT", "DRAFT"}
LOW_VALUE_LABELS = {"CATEGORY_PROMOTIONS", "CATEGORY_SOCIAL", "CATEGORY_UPDATES"}
SENSITIVE_TERMS = {
    "invoice", "receipt", "tax", "contract", "legal", "medical", "bank",
    "statement", "password", "security", "reservation", "booking", "order",
}


def evaluate(candidate: EmailCandidate) -> RuleResult:
    labels = set(candidate.label_ids)
    text = f"{candidate.subject} {candidate.sender}".lower()
    reasons: list[str] = []

    protected = labels & PROTECTED_LABELS
    if protected:
        reasons.append(f"Protected label: {', '.join(sorted(protected))}")
        return RuleResult(SafetyDecision.PROTECTED, -100, reasons)
    sensitive = sorted(term for term in SENSITIVE_TERMS if term in text)
    if sensitive:
        reasons.append(f"Potentially important content: {', '.join(sensitive)}")
        return RuleResult(SafetyDecision.PROTECTED, -80, reasons)

    score = 0
    if candidate.size_bytes >= 10 * 1_048_576:
        score += 40
        reasons.append("Larger than 10 MB")
    elif candidate.size_bytes >= 5 * 1_048_576:
        score += 25
        reasons.append("Larger than 5 MB")
    if labels & LOW_VALUE_LABELS:
        score += 35
        reasons.append("Promotion, social, or update category")
    if candidate.query_source.startswith("older:"):
        score += 20
        reasons.append("Older message")
    if "unsubscribe" in candidate.subject.lower():
        score += 10
        reasons.append("Newsletter signal")

    decision = SafetyDecision.SAFE if score >= 60 else SafetyDecision.REVIEW
    if not reasons:
        reasons.append("No strong deterministic signal")
    return RuleResult(decision, score, reasons)


def apply_rules(candidate: EmailCandidate) -> EmailCandidate:
    result = evaluate(candidate)
    candidate.decision = result.decision
    candidate.score = result.score
    candidate.reasons = result.reasons
    return candidate

