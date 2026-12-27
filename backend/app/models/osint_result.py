import uuid
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)

from app.database import Base


class OsintResult(Base):
    __tablename__ = "osint_results"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    entity_id = Column(Uuid, ForeignKey("entities.id", ondelete="CASCADE"), nullable=False)
    case_id = Column(Uuid, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False)
    source = Column(String(20), nullable=False)
    title = Column(String(300), nullable=False)
    url = Column(String(500), nullable=False)
    summary = Column(Text, nullable=True)
    fetched_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("entity_id", "source", "url", name="uq_osint_entity_source_url"),
    )
