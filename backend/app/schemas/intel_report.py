from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

INTEL_SOURCES = Literal["manual", "osint", "news", "social", "intercept"]


class IntelReportCreate(BaseModel):
    case_id: UUID
    content: str
    title: str | None = None
    source: INTEL_SOURCES = "manual"
    confidence: float = 0.5

    @field_validator("confidence")
    @classmethod
    def confidence_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")
        return v


class IntelReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    case_id: UUID
    title: str | None
    content: str
    source: str
    confidence: float
    created_by: UUID
    created_at: datetime
