from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.entity import Entity
from app.models.relationship import Relationship
from app.models.user import User
from app.ownership import get_owned_case
from app.schemas.entity import RelationshipCreate, RelationshipOut

router = APIRouter(prefix="/relationships", tags=["relationships"])


@router.post("")
def create_relationship(
    payload: RelationshipCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entities = []
    for entity_id, label in [(payload.entity_a, "entity_a"), (payload.entity_b, "entity_b")]:
        entity = db.query(Entity).filter(Entity.id == entity_id).first()
        if not entity:
            raise HTTPException(status_code=404, detail=f"{label} not found")
        get_owned_case(db, entity.case_id, current_user)
        entities.append(entity)
    if entities[0].case_id != entities[1].case_id:
        raise HTTPException(status_code=422, detail="Entities must belong to the same case")
    rel = Relationship(
        entity_a=payload.entity_a,
        entity_b=payload.entity_b,
        relationship_type=payload.relationship_type,
        strength=payload.strength,
        notes=payload.notes,
    )
    db.add(rel)
    db.commit()
    db.refresh(rel)
    return {"data": RelationshipOut.model_validate(rel), "message": "Relationship created", "success": True}


@router.get("")
def list_relationships(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    entity_ids = [
        e.id for e in db.query(Entity.id).filter(Entity.case_id == case_id).all()
    ]
    rels = db.query(Relationship).filter(
        (Relationship.entity_a.in_(entity_ids)) | (Relationship.entity_b.in_(entity_ids))
    ).all()
    return {"data": [RelationshipOut.model_validate(r) for r in rels], "message": "Relationships retrieved", "success": True}


@router.delete("/{relationship_id}")
def delete_relationship(
    relationship_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rel = db.query(Relationship).filter(Relationship.id == relationship_id).first()
    if not rel:
        raise HTTPException(status_code=404, detail="Relationship not found")
    entity = db.query(Entity).filter(Entity.id == rel.entity_a).first()
    if entity:
        get_owned_case(db, entity.case_id, current_user)
    db.delete(rel)
    db.commit()
    return {"data": None, "message": "Relationship deleted", "success": True}
