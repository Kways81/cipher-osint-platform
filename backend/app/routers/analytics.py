from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.alert import Alert
from app.models.analytics_run import AnalyticsRun
from app.models.case import Case
from app.models.entity import Entity
from app.models.osint_result import OsintResult
from app.models.relationship import Relationship
from app.models.user import User
from app.ownership import get_owned_case, owned_case_ids
from app.schemas.analytics import AnalyticsRunOut
from app.schemas.entity import EntityOut
from app.services.r_bridge import (
    RScriptError,
    run_anomaly_detection,
    run_network_analysis,
    run_risk_scoring,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _build_payload(entities, db):
    entity_ids = [e.id for e in entities]
    osint_counts = dict(
        db.query(OsintResult.entity_id, func.count(OsintResult.id))
        .filter(OsintResult.entity_id.in_(entity_ids))
        .group_by(OsintResult.entity_id)
        .all()
    )
    entities_data = [
        {
            "id": str(e.id),
            "name": e.name,
            "type": e.type,
            "osint_count": osint_counts.get(e.id, 0),
            "risk_score": e.risk_score,
        }
        for e in entities
    ]
    rel_rows = (
        db.query(Relationship)
        .filter(
            (Relationship.entity_a.in_(entity_ids)) | (Relationship.entity_b.in_(entity_ids))
        )
        .all()
    )
    relationships_data = [
        {"entity_a": str(r.entity_a), "entity_b": str(r.entity_b), "strength": r.strength}
        for r in rel_rows
    ]
    return entities_data, relationships_data


@router.post("/run")
def run_analytics(
    case_id: UUID = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)

    pending = (
        db.query(AnalyticsRun)
        .filter(AnalyticsRun.case_id == case_id, AnalyticsRun.status == "pending")
        .first()
    )
    if pending:
        raise HTTPException(status_code=409, detail="Analysis already in progress")

    entities = db.query(Entity).filter(Entity.case_id == case_id).all()
    if not entities:
        raise HTTPException(status_code=422, detail="Case has no entities to analyse")

    entities_data, relationships_data = _build_payload(entities, db)

    run = AnalyticsRun(case_id=case_id, status="pending")
    db.add(run)
    db.commit()
    db.refresh(run)

    try:
        # 1. Risk scoring — results write back to entity.risk_score
        risk_results = run_risk_scoring(entities_data, relationships_data)
        entity_map = {e.id: e for e in entities}
        for r in risk_results:
            try:
                eid = UUID(r["entity_id"])
            except (ValueError, KeyError):
                continue
            if eid in entity_map:
                entity_map[eid].risk_score = r["risk_score"]

        # Refresh entities_data with updated risk scores for subsequent scripts
        for ed in entities_data:
            eid = UUID(ed["id"])
            if eid in entity_map:
                ed["risk_score"] = entity_map[eid].risk_score

        # 2. Network analysis — centrality/community into entity.entity_metadata["analytics"]
        network_result = run_network_analysis(entities_data, relationships_data)
        for c in network_result.get("centrality", []):
            try:
                eid = UUID(c["entity_id"])
            except (ValueError, KeyError):
                continue
            if eid in entity_map:
                current_meta = dict(entity_map[eid].entity_metadata or {})
                current_meta["analytics"] = {
                    "degree": c["degree"],
                    "betweenness": c["betweenness"],
                    "community": c["community"],
                }
                entity_map[eid].entity_metadata = current_meta

        # 3. Anomaly detection — creates Alert records (deduped by entity_id + message)
        anomaly_results = run_anomaly_detection(entities_data, relationships_data)
        for a in anomaly_results:
            try:
                eid = UUID(a["entity_id"])
            except (ValueError, KeyError):
                continue
            if eid not in entity_map:
                continue
            existing = (
                db.query(Alert)
                .filter(Alert.entity_id == eid, Alert.message == a["message"])
                .first()
            )
            if not existing:
                db.add(Alert(
                    case_id=case_id,
                    entity_id=eid,
                    message=a["message"],
                    severity=a["severity"],
                ))
        db.commit()

        run.status = "complete"
        run.network_paths = network_result.get("paths", [])
        run.ran_at = datetime.utcnow()  # noqa: DTZ003
        db.commit()
        db.refresh(run)

        return {
            "data": AnalyticsRunOut.model_validate(run),
            "message": "Analysis complete",
            "success": True,
        }

    except RScriptError as exc:
        run.status = "failed"
        run.error = str(exc)
        db.commit()
        raise HTTPException(status_code=500, detail=f"R script error: {exc}")


@router.get("/results")
def get_results(
    case_id: UUID = Query(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_case(db, case_id, current_user)
    run = (
        db.query(AnalyticsRun)
        .filter(AnalyticsRun.case_id == case_id, AnalyticsRun.status == "complete")
        .order_by(desc(AnalyticsRun.ran_at))
        .first()
    )
    entities = db.query(Entity).filter(Entity.case_id == case_id).all()
    return {
        "data": {
            "run": AnalyticsRunOut.model_validate(run) if run else None,
            "entities": [EntityOut.model_validate(e) for e in entities],
        },
        "message": "Analytics results retrieved",
        "success": True,
    }


@router.get("/global")
def get_global(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = db.query(Entity, Case.title).join(Case, Entity.case_id == Case.id).filter(Case.id.in_(owned_case_ids(db, current_user))).all()

    if not rows:
        return {
            "data": {"average_risk_score": 0.0, "total_anomalies": 0, "top_entities": []},
            "message": "Global analytics retrieved",
            "success": True,
        }

    scores = [r.Entity.risk_score for r in rows]
    avg_risk = round(sum(scores) / len(scores), 4)
    total_anomalies = db.query(func.count(Alert.id)).filter(Alert.case_id.in_(owned_case_ids(db, current_user))).scalar() or 0
    top = sorted(rows, key=lambda r: r.Entity.risk_score, reverse=True)[:10]

    return {
        "data": {
            "average_risk_score": avg_risk,
            "total_anomalies": total_anomalies,
            "top_entities": [
                {
                    "id": str(r.Entity.id),
                    "name": r.Entity.name,
                    "type": r.Entity.type,
                    "risk_score": r.Entity.risk_score,
                    "case_title": r.title,
                    "case_id": str(r.Entity.case_id),
                }
                for r in top
            ],
        },
        "message": "Global analytics retrieved",
        "success": True,
    }
