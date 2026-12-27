from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.alert import Alert
from app.models.entity import Entity
from app.models.user import User
from app.ownership import get_owned_case
from app.schemas.alert import AlertCreate, AlertOut

router = APIRouter(prefix="/alerts", tags=["alerts"])


def _get_alert_or_404(alert_id: UUID, db: Session, user: User) -> Alert:
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    get_owned_case(db, alert.case_id, user)
    return alert


@router.post("")
def create_alert(
    payload: AlertCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, payload.case_id, current_user)
    if payload.entity_id is not None:
        entity = db.query(Entity).filter(Entity.id == payload.entity_id).first()
        if not entity or entity.case_id != payload.case_id:
            raise HTTPException(status_code=422, detail="Entity does not belong to this case")
    alert = Alert(
        case_id=payload.case_id,
        entity_id=payload.entity_id,
        message=payload.message,
        severity=payload.severity,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return {"data": AlertOut.model_validate(alert), "message": "Alert created", "success": True}


@router.get("")
def list_alerts(
    case_id: UUID,
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    q = db.query(Alert).filter(Alert.case_id == case_id)
    if unread_only:
        q = q.filter(Alert.is_read == False)
    return {"data": [AlertOut.model_validate(a) for a in q.all()], "message": "Alerts retrieved", "success": True}


@router.patch("/{alert_id}/acknowledge")
def acknowledge_alert(
    alert_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alert = _get_alert_or_404(alert_id, db, current_user)
    alert.is_read = True
    db.commit()
    db.refresh(alert)
    return {"data": AlertOut.model_validate(alert), "message": "Alert acknowledged", "success": True}


@router.delete("/{alert_id}")
def delete_alert(
    alert_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    alert = _get_alert_or_404(alert_id, db, current_user)
    db.delete(alert)
    db.commit()
    return {"data": None, "message": "Alert deleted", "success": True}
