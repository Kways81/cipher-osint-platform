import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text, Uuid

from app.database import Base


class Case(Base):
    __tablename__ = "cases"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    title = Column(String(100), nullable=False)
    description = Column(Text)
    status = Column(String(20), nullable=False, default="open")
    priority = Column(String(10), nullable=False, default="low")
    # NOTE: schema.sql has ON DELETE SET NULL + NOT NULL — contradictory; resolve before deleting analysts
    created_by = Column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    assigned_to = Column(Uuid, ForeignKey("users.id", ondelete="SET NULL"))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
