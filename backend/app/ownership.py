"""Per-user isolation helpers.

A case is visible only to its creator or assignee. Non-owners get 404,
not 403, so the existence of other analysts' cases is not leaked.
All case-scoped routers gate through these helpers.
"""
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.user import User


def owned_cases_query(db: Session, user: User):
    return db.query(Case).filter(
        or_(Case.created_by == user.id, Case.assigned_to == user.id)
    )


def get_owned_case(db: Session, case_id: UUID, user: User) -> Case:
    case = owned_cases_query(db, user).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


def owned_case_ids(db: Session, user: User) -> list[UUID]:
    return [row[0] for row in owned_cases_query(db, user).with_entities(Case.id).all()]
