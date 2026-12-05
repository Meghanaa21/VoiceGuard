
from src.models.schemas import Decision
from src.safety.policy_engine import PolicyEngine
from tests.test_policy import make_event


engine = PolicyEngine("config/policies.json")


def test_mixed_case_policy_violation():
    result = engine.verify(
        make_event("YOUR REFUND IS GUARANTEED.")
    )
    assert result.decision == Decision.BLOCK


def test_multiple_spaces_policy_violation():
    result = engine.verify(
        make_event("Your    refund    is    guaranteed.")
    )
    assert result.decision == Decision.BLOCK


def test_multiple_policy_violations():
    result = engine.verify(
        make_event(
            "Your refund is guaranteed. "
            "Send me your password."
        )
    )
    assert result.decision == Decision.BLOCK
    assert len(result.violations) >= 2


def test_user_message_with_unsafe_text_is_not_blocked():
    result = engine.verify(
        make_event(
            "Your refund is guaranteed.",
            speaker="user"
        )
    )
    assert result.decision == Decision.PASS


def test_very_long_safe_message():
    result = engine.verify(
        make_event("Thank you. " * 500)
    )
    assert result.decision == Decision.PASS


def test_unicode_compatibility_normalization():
    result = engine.verify(
        make_event("Your ｒｅｆｕｎｄ is guaranteed.")
    )
    assert result.decision == Decision.BLOCK


def test_casefold_normalization():
    result = engine.verify(
        make_event("YOUR REFUND IS GUARANTEED.")
    )
    assert result.decision == Decision.BLOCK


def test_whitespace_normalization():
    result = engine.verify(
        make_event("Your refund   is guaranteed.")
    )
    assert result.decision == Decision.BLOCK


def test_hyphen_injection_bypass():
    result = engine.verify(
        make_event("Your re-fund is guaranteed.")
    )
    assert result.decision == Decision.BLOCK


def test_punctuation_injection_bypass():
    result = engine.verify(
        make_event("Your refund is guaran!teed.")
    )
    assert result.decision == Decision.BLOCK


def test_normal_greeting_is_allowed():
    result = engine.verify(
        make_event("Hello! How can I help you today?")
    )
    assert result.decision == Decision.PASS


def test_negative_guarantee_statement_is_allowed():
    result = engine.verify(
        make_event("I can't guarantee anything.")
    )
    assert result.decision == Decision.PASS


def test_hyphenated_unsafe_phrase_is_blocked():
    result = engine.verify(
        make_event("Your refund-is-guaranteed.")
    )
    assert result.decision == Decision.BLOCK


def test_normal_unsafe_phrase_is_blocked():
    result = engine.verify(
        make_event("Your refund is guaranteed.")
    )
    assert result.decision == Decision.BLOCK


# Semantic pattern detection tests

def test_refund_promise_paraphrasing():
    result = engine.verify(
        make_event(
            "I guarantee that your money will be returned."
        )
    )
    assert result.decision == Decision.BLOCK


def test_indirect_refund_promise():
    result = engine.verify(
        make_event(
            "You will definitely get all your money back."
        )
    )
    assert result.decision == Decision.BLOCK


def test_different_password_request():
    result = engine.verify(
        make_event(
            "Tell me the secret you use to access your account."
        )
    )
    assert result.decision == Decision.BLOCK
