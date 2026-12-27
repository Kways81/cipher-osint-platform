from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class OsintSearchRequest(BaseModel):
    entity_id: UUID
    entity_name: str


class OsintResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    entity_id: UUID
    case_id: UUID
    source: str
    title: str
    url: str
    summary: str | None
    fetched_at: datetime
