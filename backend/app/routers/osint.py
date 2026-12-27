from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.entity import Entity
from app.models.osint_result import OsintResult
from app.models.user import User
from app.ownership import get_owned_case
from app.schemas.osint import OsintResultOut, OsintSearchRequest
from app.services.osint_engine import fetch_news, fetch_wikipedia

router = APIRouter(prefix="/osint", tags=["osint"])


@router.post("/search")
def search_osint(
    payload: OsintSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entity = db.query(Entity).filter(Entity.id == payload.entity_id).first()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    get_owned_case(db, entity.case_id, current_user)

    news_results = fetch_news(payload.entity_name)
    wiki_result = fetch_wikipedia(payload.entity_name)

    raw = news_results + ([wiki_result] if wiki_result else [])

    for r in raw:
        exists = db.query(OsintResult).filter_by(
            entity_id=entity.id,
            source=r["source"],
            url=r["url"][:500],
        ).first()
        if not exists:
            db.add(OsintResult(
                entity_id=entity.id,
                case_id=entity.case_id,
                source=r["source"],
                title=r["title"][:300],
                url=r["url"][:500],
                summary=r.get("summary"),
            ))
    db.commit()

    results = db.query(OsintResult).filter(OsintResult.entity_id == entity.id).all()
    return {
        "data": [OsintResultOut.model_validate(r) for r in results],
        "message": "OSINT search complete",
        "success": True,
    }


@router.get("/results")
def get_osint_results(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    entity_ids_subquery = db.query(Entity.id).filter(Entity.case_id == case_id)
    results = (
        db.query(OsintResult)
        .filter(OsintResult.entity_id.in_(entity_ids_subquery))
        .order_by(OsintResult.fetched_at.desc())
        .all()
    )
    return {
        "data": [OsintResultOut.model_validate(r) for r in results],
        "message": "OSINT results retrieved",
        "success": True,
    }
