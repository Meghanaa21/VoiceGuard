
import hashlib
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from src.audit.logger import AuditLogger, DuplicateEventConflict
from src.models.schemas import ConversationEvent, VerificationResult
from src.safety.policy_engine import PolicyEngine, PolicyConfigurationError


router = APIRouter(prefix="/api/v1", tags=["VoiceGuard"])

PROJECT_ROOT = Path(__file__).resolve().parents[2]

try:
    engine = PolicyEngine(PROJECT_ROOT / "config" / "policies.json")
except PolicyConfigurationError as exc:
    raise RuntimeError(f"Policy configuration error: {exc}") from exc

audit_logger = AuditLogger(PROJECT_ROOT / "data" / "audit.jsonl")


def get_event_fingerprint(event: ConversationEvent) -> str:
    payload = json.dumps(
        event.model_dump(mode="json"),
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@router.post("/verify", response_model=VerificationResult)
def verify_event(event: ConversationEvent):
    fingerprint = get_event_fingerprint(event)

    try:
        return audit_logger.get_or_record(
            tenant_id=event.tenant_id,
            call_id=event.call_id,
            event_id=event.event_id,
            fingerprint=fingerprint,
            create_result=lambda: engine.verify(event),
        )

    except DuplicateEventConflict as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Event verification service temporarily unavailable",
        ) from exc
