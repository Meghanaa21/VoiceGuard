
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.audit.logger import AuditLogger, DuplicateEventConflict
from src.models.schemas import VerificationResult, Decision, Severity


def make_result(fingerprint):
    return VerificationResult(
        tenant_id="demo",
        call_id="CALL_001",
        event_id="EVENT_001",
        event_fingerprint=fingerprint,
        decision=Decision.PASS,
        risk_level=Severity.LOW,
        violations=[],
        policy_version="1.0.0",
        reason="Safe event",
    )


def test_duplicate_event_returns_existing_result(tmp_path):
    logger = AuditLogger(tmp_path / "audit.jsonl")
    calls = []

    def create():
        calls.append(1)
        return make_result("fingerprint-1")

    first = logger.get_or_record(
        "demo", "CALL_001", "EVENT_001", "fingerprint-1", create
    )
    second = logger.get_or_record(
        "demo", "CALL_001", "EVENT_001", "fingerprint-1", create
    )

    assert first == second
    assert len(calls) == 1


def test_conflicting_event_id_raises_error(tmp_path):
    logger = AuditLogger(tmp_path / "audit.jsonl")

    logger.get_or_record(
        "demo", "CALL_001", "EVENT_001",
        "fingerprint-1",
        lambda: make_result("fingerprint-1"),
    )

    with pytest.raises(DuplicateEventConflict):
        logger.get_or_record(
            "demo", "CALL_001", "EVENT_001",
            "fingerprint-2",
            lambda: make_result("fingerprint-2"),
        )


def test_concurrent_duplicate_events_create_one_record(tmp_path):
    logger = AuditLogger(tmp_path / "audit.jsonl")

    def submit():
        return logger.get_or_record(
            "demo", "CALL_001", "EVENT_001",
            "fingerprint-1",
            lambda: make_result("fingerprint-1"),
        )

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(lambda _: submit(), range(20)))

    assert all(result == results[0] for result in results)

    lines = (tmp_path / "audit.jsonl").read_text().strip().splitlines()
    assert len(lines) == 1


def test_duplicate_event_is_detected_after_logger_restart(tmp_path):
    audit_path = tmp_path / "audit.jsonl"

    # First application instance
    logger1 = AuditLogger(audit_path)

    original = logger1.get_or_record(
        "demo",
        "CALL_001",
        "EVENT_001",
        "fingerprint-1",
        lambda: make_result("fingerprint-1"),
    )

    # Simulate application restart
    logger2 = AuditLogger(audit_path)

    duplicate = logger2.get_or_record(
        "demo",
        "CALL_001",
        "EVENT_001",
        "fingerprint-1",
        lambda: pytest.fail("Duplicate event should not be recreated"),
    )

    assert duplicate == original
    assert len(audit_path.read_text().strip().splitlines()) == 1
