# backend/app/api/aml_routes.py

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.aml_service import aml_service

logger = logging.getLogger("app.api.aml_routes")

router = APIRouter(
    prefix="/aml",
    tags=["AML"],
)


@router.get("/structuring/{account_id}")
def detect_structuring(
    account_id: str,
    threshold: float = Query(10000.0, description="Transaction reporting threshold"),
    window_days: int = Query(7, ge=1, le=90, description="Lookback window in days"),
    db: Session = Depends(get_db),
):
    """
    Detects transaction structuring (smurfing) patterns for an account.
    Looks for multiple transactions just below a reporting threshold within a time window.
    """
    if not account_id.strip():
        raise HTTPException(status_code=400, detail="account_id must not be empty.")

    return aml_service.detect_structuring(
        db=db,
        account_id=account_id.strip(),
        threshold=threshold,
        window_days=window_days,
    )


@router.get("/layering/{account_id}")
def detect_layering(
    account_id: str,
    db: Session = Depends(get_db),
):
    """
    Detects fund layering patterns using Neo4j graph multi-hop analysis.
    Identifies rapid multi-hop transfers designed to obscure fund origins.
    """
    if not account_id.strip():
        raise HTTPException(status_code=400, detail="account_id must not be empty.")

    return aml_service.detect_layering(db=db, account_id=account_id.strip())


@router.get("/high-risk-accounts")
def get_high_risk_accounts(
    min_flagged_count: int = Query(3, ge=1, description="Minimum number of flagged transactions"),
    db: Session = Depends(get_db),
):
    """
    Returns accounts with multiple flagged transactions — systematic AML risk indicators.
    """
    accounts = aml_service.get_high_risk_accounts(db=db, min_flagged_count=min_flagged_count)

    return {
        "total_high_risk_accounts": len(accounts),
        "min_flagged_threshold": min_flagged_count,
        "accounts": accounts,
    }


@router.get("/scan/{account_id}")
def run_aml_scan(
    account_id: str,
    db: Session = Depends(get_db),
):
    """
    Runs a comprehensive AML scan combining structuring and layering detection.
    Returns a unified AML risk score and detected patterns.
    """
    if not account_id.strip():
        raise HTTPException(status_code=400, detail="account_id must not be empty.")

    return aml_service.run_full_aml_scan(db=db, account_id=account_id.strip())
