# backend/app/api/case_routes.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.case import Case

from app.schemas.case_schema import (
    CaseResponse,
    CaseUpdate,
)

router = APIRouter(
    prefix="/cases",
    tags=["Cases"],
)


@router.get("/")
def get_all_cases(
    db: Session = Depends(get_db),
):
    return db.query(Case).all()


@router.get("/{case_id}")
def get_case(
    case_id: str,
    db: Session = Depends(get_db),
):

    case = (
        db.query(Case)
        .filter(
            Case.case_id == case_id
        )
        .first()
    )

    if not case:
        raise HTTPException(
            status_code=404,
            detail="Case not found",
        )

    return case


@router.patch("/{case_id}")
def update_case(
    case_id: str,
    payload: CaseUpdate,
    db: Session = Depends(get_db),
):

    case = (
        db.query(Case)
        .filter(
            Case.case_id == case_id
        )
        .first()
    )

    if not case:
        raise HTTPException(
            status_code=404,
            detail="Case not found",
        )

    case.status = payload.status
    case.assigned_to = payload.assigned_to

    db.commit()
    db.refresh(case)

    return case