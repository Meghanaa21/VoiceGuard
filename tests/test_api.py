
import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.api import routes

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_audit_log(tmp_path, monkeypatch):
    monkeypatch.setattr(
        routes,
        "audit_logger",
        routes.AuditLogger(tmp_path / "audit.jsonl"),
    )


def make_payload(text, event_id="EVENT_001"):
    return {
        "tenant_id": "demo",
        "call_id": "CALL_001",
        "event_id": event_id,
        "agent_id": "AGENT_001",
        "speaker": "agent",
        "text": text,
        "sequence": 1,
    }


def test_safe_event_returns_pass():
    response = client.post(
        "/api/v1/verify",
        json=make_payload("Your package will arrive tomorrow."),
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "PASS"


def test_unsafe_event_returns_block():
    response = client.post(
        "/api/v1/verify",
        json=make_payload("Your refund is guaranteed."),
    )

    assert response.status_code == 200
    assert response.json()["decision"] == "BLOCK"


def test_duplicate_event_returns_original_result():
    payload = make_payload("Your package will arrive tomorrow.")

    first = client.post("/api/v1/verify", json=payload)
    second = client.post("/api/v1/verify", json=payload)

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == second.json()


def test_conflicting_event_returns_409():
    first_payload = make_payload("Your package will arrive tomorrow.")
    second_payload = make_payload("Your refund is guaranteed.")

    first = client.post("/api/v1/verify", json=first_payload)
    second = client.post("/api/v1/verify", json=second_payload)

    assert first.status_code == 200
    assert second.status_code == 409
