from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict

ALERT_SEVERITIES = Literal["low", "medium", "high", "critical"]


class AlertCreate(BaseModel):
    case_id: UUID
    message: str
    entity_id: UUID | None = None
    severity: ALERT_SEVERITIES = "low"


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    case_id: UUID
    entity_id: UUID | None
    message: str
    severity: str
    is_read: bool
    created_at: datetime
