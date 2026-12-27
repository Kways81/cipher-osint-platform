from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.case import Case
from app.models.user import User
from app.ownership import get_owned_case, owned_cases_query
from app.schemas.case import CaseCreate, CaseOut, CaseUpdate

router = APIRouter(prefix="/cases", tags=["cases"])

@router.post("")
def create_case(payload: CaseCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    case = Case(**payload.model_dump(), created_by=current_user.id)
    db.add(case)
    db.commit()
    db.refresh(case)
    return {"data": CaseOut.model_validate(case), "message": "Case created", "success": True}

@router.get("")
def list_cases(
    status: str | None = None,
    priority: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = owned_cases_query(db, current_user)
    if status:
        q = q.filter(Case.status == status)
    if priority:
        q = q.filter(Case.priority == priority)
    return {"data": [CaseOut.model_validate(c) for c in q.all()], "message": "Cases retrieved", "success": True}

@router.get("/{case_id}")
def get_case(case_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    case = get_owned_case(db, case_id, current_user)
    return {"data": CaseOut.model_validate(case), "message": "Case retrieved", "success": True}

@router.patch("/{case_id}")
def update_case(case_id: UUID, payload: CaseUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    case = get_owned_case(db, case_id, current_user)
    updates = payload.model_dump(exclude_unset=True)
    if "assigned_to" in updates and updates["assigned_to"] != case.assigned_to:
        if case.created_by != current_user.id:
            raise HTTPException(status_code=403, detail="Only the case creator can change assignment")
        if updates["assigned_to"] is not None and not db.query(User).filter(User.id == updates["assigned_to"]).first():
            raise HTTPException(status_code=422, detail="Assignee not found")
    for field, value in updates.items():
        setattr(case, field, value)
    db.commit()
    db.refresh(case)
    return {"data": CaseOut.model_validate(case), "message": "Case updated", "success": True}

@router.delete("/{case_id}")
def delete_case(case_id: UUID, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    case = get_owned_case(db, case_id, current_user)
    if case.created_by != current_user.id:
        raise HTTPException(status_code=403, detail="Only the case creator can delete this case")
    db.delete(case)
    db.commit()
    return {"data": None, "message": "Case deleted", "success": True}
