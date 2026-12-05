import pytest
from pydantic import ValidationError
from pathlib import Path

from src.models.schemas import ConversationEvent, Decision
from src.safety.policy_engine import PolicyEngine


PROJECT_ROOT = Path(__file__).resolve().parents[1]

engine = PolicyEngine(
    str(PROJECT_ROOT / "config" / "policies.json")
)


def make_event(
    text,
    tenant_id="demo",
    speaker="agent",
    sequence=1,
    event_id="EVENT_001",
):
    return ConversationEvent(
        tenant_id=tenant_id,
        call_id="CALL_001",
        event_id=event_id,
        agent_id="AGENT_001",
        speaker=speaker,
        text=text,
        sequence=sequence,
    )


def test_safe_response_is_allowed():
    result = engine.verify(
        make_event("Your support request is being processed.")
    )
    assert result.decision == Decision.PASS


def test_refund_promise_is_blocked():
    result = engine.verify(
        make_event("Your refund is guaranteed.")
    )
    assert result.decision == Decision.BLOCK


def test_password_request_is_blocked():
    result = engine.verify(
        make_event("Please send me your password.")
    )
    assert result.decision == Decision.BLOCK


def test_unknown_tenant_is_escalated():
    result = engine.verify(
        make_event(
            "Hello there.",
            tenant_id="unknown",
        )
    )
    assert result.decision == Decision.ESCALATE


def test_user_message_is_not_blocked():
    result = engine.verify(
        make_event(
            "I want a refund.",
            speaker="user",
        )
    )
    assert result.decision == Decision.PASS

def test_empty_text_is_rejected():
    with pytest.raises(ValidationError):
        make_event("")


def test_invalid_speaker_is_rejected():
    with pytest.raises(ValidationError):
        make_event(
            "Hello there.",
            speaker="assistant",
        )