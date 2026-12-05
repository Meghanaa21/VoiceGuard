from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class Decision(str, Enum):
    PASS = "PASS"
    BLOCK = "BLOCK"
    ESCALATE = "ESCALATE"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Action(str, Enum):
    BLOCK = "BLOCK"
    ESCALATE = "ESCALATE"


class ConversationEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tenant_id: str = Field(min_length=1)
    call_id: str = Field(min_length=1)
    event_id: str = Field(min_length=1)
    agent_id: str = Field(min_length=1)
    speaker: str = Field(pattern="^(agent|user)$")
    text: str = Field(min_length=1, max_length=10000)
    sequence: int = Field(ge=0)


class Violation(BaseModel):
    policy_id: str
    severity: Severity
    description: str


class VerificationResult(BaseModel):
    call_id: str
    event_id: str
    decision: Decision
    risk_level: Severity
    violations: list[Violation]
    policy_version: str
    reason: str
    tenant_id: str
    event_fingerprint: str