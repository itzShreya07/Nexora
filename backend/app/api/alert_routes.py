import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.alert import Alert

from app.schemas.alert_schema import (
    AlertCreate,
    AlertUpdate,
)

router = APIRouter(
    prefix="/alerts",
    tags=["Alerts"],
)


@router.post("/")
def create_alert(
    payload: AlertCreate,
    db: Session = Depends(get_db),
):

    alert = Alert(
        alert_id=str(uuid.uuid4()),
        transaction_id=payload.transaction_id,
        risk_level=payload.risk_level,
        message=payload.message,
    )

    db.add(alert)
    db.commit()
    db.refresh(alert)

    return alert


@router.get("/")
def get_alerts(
    db: Session = Depends(get_db),
):
    return db.query(Alert).all()


@router.patch("/{alert_id}")
def update_alert(
    alert_id: str,
    payload: AlertUpdate,
    db: Session = Depends(get_db),
):

    alert = (
        db.query(Alert)
        .filter(Alert.alert_id == alert_id)
        .first()
    )

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found",
        )

    alert.status = payload.status

    db.commit()
    db.refresh(alert)

    return alert