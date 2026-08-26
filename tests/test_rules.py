from app.models import EmailCandidate, SafetyDecision
from app.services.rules import evaluate


def candidate(**overrides):
    data = dict(id="1", thread_id="t", subject="Weekly newsletter unsubscribe", sender="news@example.com",
                received="2024-01-01", size_bytes=12 * 1_048_576,
                label_ids=["CATEGORY_PROMOTIONS"], query_source="older:promotions")
    data.update(overrides)
    return EmailCandidate(**data)


def test_large_old_promotion_is_safe_candidate():
    result = evaluate(candidate())
    assert result.decision == SafetyDecision.SAFE
    assert result.score >= 60


def test_starred_message_is_always_protected():
    result = evaluate(candidate(label_ids=["STARRED", "CATEGORY_PROMOTIONS"]))
    assert result.decision == SafetyDecision.PROTECTED
    assert result.score < 0


def test_sensitive_subject_is_protected():
    result = evaluate(candidate(subject="Your tax receipt", label_ids=[]))
    assert result.decision == SafetyDecision.PROTECTED


def test_weak_signal_requires_review():
    result = evaluate(candidate(subject="Hello", size_bytes=1000, label_ids=[], query_source="manual"))
    assert result.decision == SafetyDecision.REVIEW

