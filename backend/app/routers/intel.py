from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.intel_report import IntelReport
from app.models.user import User
from app.ownership import get_owned_case
from app.schemas.intel_report import IntelReportCreate, IntelReportOut

router = APIRouter(prefix="/intel", tags=["intel"])


def _get_report_or_404(report_id: UUID, db: Session, user: User) -> IntelReport:
    report = db.query(IntelReport).filter(IntelReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Intel report not found")
    get_owned_case(db, report.case_id, user)
    return report


@router.post("")
def create_intel_report(
    payload: IntelReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, payload.case_id, current_user)
    report = IntelReport(
        case_id=payload.case_id,
        title=payload.title,
        content=payload.content,
        source=payload.source,
        confidence=payload.confidence,
        created_by=current_user.id,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"data": IntelReportOut.model_validate(report), "message": "Intel report created", "success": True}


@router.get("")
def list_intel_reports(
    case_id: UUID,
    source: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    q = db.query(IntelReport).filter(IntelReport.case_id == case_id)
    if source:
        q = q.filter(IntelReport.source == source)
    return {"data": [IntelReportOut.model_validate(r) for r in q.all()], "message": "Intel reports retrieved", "success": True}


@router.get("/{report_id}")
def get_intel_report(
    report_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_report_or_404(report_id, db, current_user)
    return {"data": IntelReportOut.model_validate(report), "message": "Intel report retrieved", "success": True}


@router.delete("/{report_id}")
def delete_intel_report(
    report_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    report = _get_report_or_404(report_id, db, current_user)
    db.delete(report)
    db.commit()
    return {"data": None, "message": "Intel report deleted", "success": True}
