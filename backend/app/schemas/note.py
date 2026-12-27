from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NoteCreate(BaseModel):
    case_id: UUID
    body: str


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    case_id: UUID
    body: str | None = None
    created_at: datetime
    updated_at: datetime
