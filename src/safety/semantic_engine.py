
import re

from src.models.schemas import Severity, Violation


class SemanticPolicyEngine:

    def __init__(self):
        self.rules = [
            {
                "policy_id": "REFUND_PROMISE_INTENT",
                "patterns": [
                    r"\bguarantee\b.*\b(money|refund)\b.*\b(returned|back)\b",
                    r"\b(definitely|certainly|surely)\b.*\b(get|receive)\b.*\b(money|refund)\b.*\bback\b",
                    r"\b(money|refund)\b.*\bwill be returned\b",
                ],
                "severity": Severity.HIGH,
                "description": "Potential unauthorized refund guarantee.",
            },
            {
                "policy_id": "CREDENTIAL_REQUEST_INTENT",
                "patterns": [
                    r"\b(secret|passcode|login code)\b.*\b(account|access)\b",
                    r"\b(tell|share|give|provide)\b.*\b(secret|passcode)\b",
                    r"\b(account access|login credentials)\b",
                ],
                "severity": Severity.CRITICAL,
                "description": "Potential request for account credentials.",
            },
        ]

    def verify(self, text: str):
        violations = []

        for rule in self.rules:
            for pattern in rule["patterns"]:
                if re.search(pattern, text, re.IGNORECASE):
                    violations.append(
                        Violation(
                            policy_id=rule["policy_id"],
                            severity=rule["severity"],
                            description=rule["description"],
                        )
                    )
                    break

        return violations
