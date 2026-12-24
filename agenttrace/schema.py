from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from uuid import uuid4
from datetime import datetime, timezone

class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    trace_id: str
    span_id: str
    parent_span_id: str | None = None
    agent_id: str
    actor_id: str
    kind: Literal["agent.start","agent.end","agent.error","agent.delegate","tool.call","policy.decision","model.call","data.read","approval"]
    occurred_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    resource: str | None = None
    policy_id: str | None = None
    outcome: str | None = None
    evidence_ref: str | None = None
    duration_ms: float | None = Field(default=None, ge=0)
