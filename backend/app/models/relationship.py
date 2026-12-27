import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Text, Uuid

from app.database import Base


class Relationship(Base):
    __tablename__ = "relationships"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    entity_a = Column(Uuid, ForeignKey("entities.id", ondelete="CASCADE"), nullable=False)
    entity_b = Column(Uuid, ForeignKey("entities.id", ondelete="CASCADE"), nullable=False)
    relationship_type = Column(String(50), nullable=False)
    strength = Column(Float, nullable=False, default=1.0)
    notes = Column(Text)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
