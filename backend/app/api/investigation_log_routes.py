import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.investigation_log import (
    InvestigationLog,
)

from app.schemas.investigation_log_schema import (
    InvestigationLogCreate,
)


router = APIRouter(
    prefix="/investigation-logs",
    tags=["Investigation Logs"],
)


@router.post("/")
def create_log(
    payload: InvestigationLogCreate,
    db: Session = Depends(get_db),
):

    log = InvestigationLog(
        log_id=str(uuid.uuid4()),
        case_id=payload.case_id,
        investigator=payload.investigator,
        action=payload.action,
        notes=payload.notes,
    )

    db.add(log)
    db.commit()
    db.refresh(log)

    return log


@router.get("/{case_id}")
def get_logs(
    case_id: str,
    db: Session = Depends(get_db),
):

    logs = (
        db.query(InvestigationLog)
        .filter(
            InvestigationLog.case_id == case_id
        )
        .all()
    )

    return logs