from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.entity import Entity
from app.models.user import User
from app.ownership import get_owned_case
from app.schemas.entity import EntityCreate, EntityOut, EntityUpdate

router = APIRouter(prefix="/entities", tags=["entities"])


def _get_entity_or_404(entity_id: UUID, db: Session, user: User) -> Entity:
    entity = db.query(Entity).filter(Entity.id == entity_id).first()
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    get_owned_case(db, entity.case_id, user)  # 404 if case not owned
    return entity


@router.post("")
def create_entity(
    payload: EntityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, payload.case_id, current_user)
    entity = Entity(
        case_id=payload.case_id,
        name=payload.name,
        type=payload.type,
        risk_score=payload.risk_score,
        entity_metadata=payload.metadata,
    )
    db.add(entity)
    db.commit()
    db.refresh(entity)
    return {"data": EntityOut.model_validate(entity), "message": "Entity created", "success": True}


@router.get("")
def list_entities(
    case_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    entities = db.query(Entity).filter(Entity.case_id == case_id).all()
    return {"data": [EntityOut.model_validate(e) for e in entities], "message": "Entities retrieved", "success": True}


@router.get("/{entity_id}")
def get_entity(
    entity_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entity = _get_entity_or_404(entity_id, db, current_user)
    return {"data": EntityOut.model_validate(entity), "message": "Entity retrieved", "success": True}


@router.patch("/{entity_id}")
def update_entity(
    entity_id: UUID,
    payload: EntityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entity = _get_entity_or_404(entity_id, db, current_user)
    updates = payload.model_dump(exclude_unset=True)
    if "metadata" in updates:
        entity.entity_metadata = updates.pop("metadata")
    for field, value in updates.items():
        setattr(entity, field, value)
    db.commit()
    db.refresh(entity)
    return {"data": EntityOut.model_validate(entity), "message": "Entity updated", "success": True}


@router.delete("/{entity_id}")
def delete_entity(
    entity_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    entity = _get_entity_or_404(entity_id, db, current_user)
    db.delete(entity)
    db.commit()
    return {"data": None, "message": "Entity deleted", "success": True}
