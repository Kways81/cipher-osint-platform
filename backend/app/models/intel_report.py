import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Text, Uuid

from app.database import Base


class IntelReport(Base):
    __tablename__ = "intel_reports"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    case_id = Column(Uuid, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(150))
    content = Column(Text, nullable=False)
    source = Column(String(50), nullable=False, default="manual")
    confidence = Column(Float, nullable=False, default=0.5)
    created_by = Column(Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
