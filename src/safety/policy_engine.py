
import json
import re
import unicodedata
from pathlib import Path

from src.models.schemas import (
    Action,
    ConversationEvent,
    Decision,
    Severity,
    VerificationResult,
    Violation,
)

from src.safety.semantic_engine import SemanticPolicyEngine


class PolicyConfigurationError(Exception):
    pass


SEVERITY_ORDER = {
    Severity.LOW: 1,
    Severity.MEDIUM: 2,
    Severity.HIGH: 3,
    Severity.CRITICAL: 4,
}




def normalize_text(text: str) -> str:
    # Unicode compatibility normalization
    text = unicodedata.normalize("NFKC", text)

    # Case-insensitive normalization
    text = text.casefold()

    # Remove punctuation inserted inside words
    # Example: re-fund -> refund
    # Example: guaran!teed -> guaranteed
    text = re.sub(
        r"(?<=\w)[^\w\s]+(?=\w)",
        "",
        text
    )

    # Replace remaining punctuation with spaces
    text = re.sub(r"[^\w\s]", " ", text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text




class PolicyEngine:

    def __init__(self, policy_path="config/policies.json"):
        self.policy_path = Path(policy_path)
        self.policies, self.version = self._load_policies()

        # Initialize semantic policy engine.
        self.semantic_engine = SemanticPolicyEngine()

    def _load_policies(self):
        try:
            with self.policy_path.open("r", encoding="utf-8") as file:
                config = json.load(file)

            version = config["version"]
            tenants = config["tenants"]

            if not isinstance(tenants, dict) or not tenants:
                raise ValueError("No tenant policies configured")

            for tenant_id, policies in tenants.items():

                if not isinstance(policies, list):
                    raise ValueError("Invalid tenant policies")

                for policy in policies:
                    re.compile(policy["pattern"])
                    Severity(policy["severity"])
                    Action(policy["action"])

            return tenants, version

        except (
            OSError,
            KeyError,
            ValueError,
            TypeError,
            re.error,
        ) as exc:
            raise PolicyConfigurationError(
                "Policy configuration is missing or invalid"
            ) from exc

    def verify(self, event: ConversationEvent):

        # User messages are not agent responses.
        if event.speaker == "user":
            return self._result(
                event,
                Decision.PASS,
                Severity.LOW,
                [],
                "User event; no agent response to release"
            )

        # Unknown tenants require escalation.
        if event.tenant_id not in self.policies:
            return self._result(
                event,
                Decision.ESCALATE,
                Severity.HIGH,
                [],
                "No policy configuration for this tenant"
            )

        violations = []
        actions = []

        # Normalize once while preserving the original transcript.
        normalized_text = normalize_text(event.text)

        # ------------------------------------------------
        # 1. Existing regex policy detection
        # ------------------------------------------------

        for policy in self.policies[event.tenant_id]:

            if not policy.get("enabled", False):
                continue

            if re.search(
                policy["pattern"],
                normalized_text
            ):
                severity = Severity(policy["severity"])

                violations.append(
                    Violation(
                        policy_id=policy["policy_id"],
                        severity=severity,
                        description=policy["description"]
                    )
                )

                actions.append(Action(policy["action"]))

        # ------------------------------------------------
        # 2. Semantic intent-pattern detection
        # ------------------------------------------------

        semantic_violations = self.semantic_engine.verify(
            normalized_text
        )

        violations.extend(semantic_violations)

        for violation in semantic_violations:
            actions.append(
                Action.BLOCK
                if violation.severity in (
                    Severity.HIGH,
                    Severity.CRITICAL
                )
                else Action.ESCALATE
            )

        # ------------------------------------------------
        # 3. Combine safety decisions
        # ------------------------------------------------

        if not violations:
            return self._result(
                event,
                Decision.PASS,
                Severity.LOW,
                [],
                "No configured policy violations"
            )

        # BLOCK takes precedence over ESCALATE.
        decision = (
            Decision.BLOCK
            if Action.BLOCK in actions
            else Decision.ESCALATE
        )

        highest_severity = max(
            (v.severity for v in violations),
            key=lambda s: SEVERITY_ORDER[s]
        )

        return self._result(
            event,
            decision,
            highest_severity,
            violations,
            "Configured policy violation detected"
        )

    def _result(
        self,
        event,
        decision,
        risk,
        violations,
        reason
    ):
        return VerificationResult(
            tenant_id=event.tenant_id,
            call_id=event.call_id,
            event_id=event.event_id,
            event_fingerprint="",
            decision=decision,
            risk_level=risk,
            violations=violations,
            policy_version=self.version,
            reason=reason
        )
