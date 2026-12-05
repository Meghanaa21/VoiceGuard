
import json
from pathlib import Path
from threading import Lock
from typing import Callable

from src.models.schemas import VerificationResult


class DuplicateEventConflict(Exception):
    """Raised when an existing event ID is reused with different content."""


class AuditLogger:
    def __init__(self, path="data/audit.jsonl"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        self._events = {}
        self._load_existing_records()

    def _event_key(self, tenant_id, call_id, event_id):
        return (tenant_id, call_id, event_id)

    def _load_existing_records(self):
        if not self.path.exists():
            return

        with self._lock:
            with self.path.open("r", encoding="utf-8") as file:
                for line in file:
                    if not line.strip():
                        continue

                    try:
                        record = json.loads(line)
                        key = self._event_key(
                            record["tenant_id"],
                            record["call_id"],
                            record["event_id"],
                        )
                        result = VerificationResult.model_validate(record)
                        self._events[key] = result
                    except (ValueError, KeyError):
                        continue

    def get_or_record(
        self,
        tenant_id,
        call_id,
        event_id,
        fingerprint,
        create_result: Callable[[], VerificationResult],
    ):
        key = self._event_key(tenant_id, call_id, event_id)

        with self._lock:
            existing = self._events.get(key)

            if existing is not None:
                if existing.event_fingerprint != fingerprint:
                    raise DuplicateEventConflict(
                        "Event ID already exists with different content"
                    )
                return existing

            result = create_result()
            result.tenant_id = tenant_id
            result.event_fingerprint = fingerprint

            with self.path.open("a", encoding="utf-8") as file:
                file.write(result.model_dump_json() + "\n")
                file.flush()

            self._events[key] = result
            return result
