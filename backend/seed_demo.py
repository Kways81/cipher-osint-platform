"""Seed fictional demo data for portfolio screenshots/demos.

All people, organisations and cases below are invented. Never seed real data.
Usage:  python seed_demo.py   (from backend/, with .env configured)
Creates demo user:  demo / demo-password-123
"""
import os

os.environ.setdefault("SECRET_KEY", "demo-secret-key-at-least-32-characters-long")
os.environ.setdefault("ENCRYPTION_KEY", "demo-encryption-key")

from app.database import Base, SessionLocal, engine
from app.models.alert import Alert
from app.models.case import Case
from app.models.entity import Entity
from app.models.intel_report import IntelReport
from app.models.note import Note
from app.models.relationship import Relationship
from app.models.user import User
from app.routers.auth import hash_password
from app.services.crypto import encrypt_note


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    if db.query(User).filter(User.username == "demo").first():
        print("Demo data already seeded.")
        return
    user = User(
        username="demo",
        email="demo@example.com",
        password_hash=hash_password("demo-password-123"),
    )
    db.add(user)
    db.flush()

    case = Case(
        title="Operation Glass Harbour",
        description="Fictional investigation into an invented shipping front company.",
        status="open",
        priority="high",
        created_by=user.id,
    )
    db.add(case)
    db.flush()

    entities = [
        Entity(case_id=case.id, name="Harbourlight Logistics Ltd", type="organisation", risk_score=0.72),
        Entity(case_id=case.id, name="Marta Ellison", type="person", risk_score=0.55),
        Entity(case_id=case.id, name="Port of Northmere", type="location", risk_score=0.30),
        Entity(case_id=case.id, name="MV Silver Gull", type="vehicle", risk_score=0.61),
    ]
    db.add_all(entities)
    db.flush()
    db.add_all([
        Relationship(entity_a=entities[1].id, entity_b=entities[0].id,
                     relationship_type="works_for", strength=0.9),
        Relationship(entity_a=entities[0].id, entity_b=entities[3].id,
                     relationship_type="owns", strength=0.8),
        Relationship(entity_a=entities[3].id, entity_b=entities[2].id,
                     relationship_type="located_at", strength=0.6),
    ])
    db.add(IntelReport(
        case_id=case.id,
        title="Fictional manifest discrepancy",
        content="Invented report: declared cargo weights differ from harbour records.",
        source="manual",
        confidence=0.7,
        created_by=user.id,
    ))
    db.add(Alert(case_id=case.id, entity_id=entities[0].id,
                 message="Risk score above threshold (fictional)", severity="high"))
    encrypted, iv = encrypt_note("Fictional analyst note: verify harbour records.")
    db.add(Note(case_id=case.id, encrypted_content=encrypted, iv=iv, created_by=user.id))
    db.commit()
    print("Seeded fictional demo data. Login: demo / demo-password-123")


if __name__ == "__main__":
    main()
