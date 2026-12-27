from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CaseCreate(BaseModel):
    title: str
    description: str | None = None
    priority: Literal["low", "medium", "high", "critical"] = "low"

class CaseUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: Literal["open", "closed", "archived"] | None = None
    priority: Literal["low", "medium", "high", "critical"] | None = None
    assigned_to: UUID | None = None

class CaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str | None
    status: str
    priority: str
    created_by: UUID
    assigned_to: UUID | None
    created_at: datetime
    updated_at: datetime
