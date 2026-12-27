from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator

ENTITY_TYPES = Literal["person", "organisation", "location", "vehicle", "asset", "event"]
RELATIONSHIP_TYPES = Literal["knows", "works_for", "located_at", "associated_with", "owns", "member_of"]


class EntityCreate(BaseModel):
    case_id: UUID
    name: str
    type: ENTITY_TYPES
    risk_score: float = 0.0
    metadata: dict[str, Any] = {}


class EntityUpdate(BaseModel):
    name: str | None = None
    type: ENTITY_TYPES | None = None
    risk_score: float | None = None
    metadata: dict[str, Any] | None = None


class EntityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    case_id: UUID
    name: str
    type: str
    risk_score: float
    metadata: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime

    @model_validator(mode="before")
    @classmethod
    def remap_entity_metadata(cls, v):
        if hasattr(v, "entity_metadata"):
            return {
                "id": v.id,
                "case_id": v.case_id,
                "name": v.name,
                "type": v.type,
                "risk_score": v.risk_score,
                "metadata": v.entity_metadata,
                "created_at": v.created_at,
                "updated_at": v.updated_at,
            }
        return v


class RelationshipCreate(BaseModel):
    entity_a: UUID
    entity_b: UUID
    relationship_type: RELATIONSHIP_TYPES
    strength: float = 1.0
    notes: str | None = None


class RelationshipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    entity_a: UUID
    entity_b: UUID
    relationship_type: str
    strength: float
    notes: str | None
    created_at: datetime
