from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AnalyticsRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    case_id: UUID
    status: str
    network_paths: list[Any] | None = None
    error: str | None = None
    ran_at: datetime | None = None
    created_at: datetime
