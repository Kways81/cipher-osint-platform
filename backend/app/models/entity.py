import uuid
from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, String, Uuid
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    case_id = Column(Uuid, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(150), nullable=False)
    type = Column(String(20), nullable=False)
    risk_score = Column(Float, nullable=False, default=0.0)
    # Mapped as 'entity_metadata' to avoid shadowing SQLAlchemy's Base.metadata
    entity_metadata = Column("metadata", JSON().with_variant(JSONB, "postgresql"), nullable=False, default=dict)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
