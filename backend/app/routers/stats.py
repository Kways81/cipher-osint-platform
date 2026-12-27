from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.case import Case
from app.models.entity import Entity
from app.models.user import User
from app.ownership import owned_case_ids

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ids = owned_case_ids(db, current_user)

    def count_cases(status: str) -> int:
        return (
            db.query(func.count(Case.id))
            .filter(Case.id.in_(ids), Case.status == status)
            .scalar()
            or 0
        )

    open_cases = count_cases("open")
    closed_cases = count_cases("closed")
    archived_cases = count_cases("archived")
    total_entities = (
        db.query(func.count(Entity.id))
        .filter(Entity.case_id.in_(ids))
        .scalar()
        or 0
    )
    return {
        "data": {
            "open_cases": open_cases,
            "closed_cases": closed_cases,
            "archived_cases": archived_cases,
            "total_cases": open_cases + closed_cases + archived_cases,
            "total_entities": total_entities,
        },
        "message": "Stats retrieved",
        "success": True,
    }
