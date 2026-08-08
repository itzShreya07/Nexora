# backend/app/api/audit_routes.py

import logging
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.audit_schema import AuditLogResponse, AuditLogListResponse
from app.services.audit_service import audit_service

logger = logging.getLogger("app.api.audit_routes")

router = APIRouter(
    prefix="/audit",
    tags=["Audit Trail & Activity Logging"],
)


@router.get("/", response_model=AuditLogListResponse)
def get_audit_logs(
    db: Session = Depends(get_db),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    search: Optional[str] = Query(None, description="Search term across action, username, path, entity"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    role: Optional[str] = Query(None, description="Filter by user role"),
    action: Optional[str] = Query(None, description="Filter by action name"),
    entity_type: Optional[str] = Query(None, description="Filter by entity type"),
    status: Optional[str] = Query(None, description="Filter by status (SUCCESS/FAILED)"),
    start_date: Optional[datetime] = Query(None, description="Filter by start timestamp"),
    end_date: Optional[datetime] = Query(None, description="Filter by end timestamp"),
    sort_by: str = Query("timestamp", description="Field to sort by"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
):
    """
    Retrieves a paginated list of audit logs based on filters.
    """
    logs, total = audit_service.get_logs(
        db=db,
        skip=skip,
        limit=limit,
        search=search,
        user_id=user_id,
        role=role,
        action=action,
        entity_type=entity_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "logs": logs,
    }


@router.get("/stats")
def get_audit_stats(db: Session = Depends(get_db)):
    """
    Returns aggregated audit activity statistics.
    """
    return audit_service.get_stats(db)


@router.get("/export")
def export_audit_logs(
    db: Session = Depends(get_db),
    search: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    entity_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
):
    """
    Exports filtered logs to a downloadable CSV format.
    """
    logs, _ = audit_service.get_logs(
        db=db,
        skip=0,
        limit=5000,  # Max limit for export
        search=search,
        user_id=user_id,
        role=role,
        action=action,
        entity_type=entity_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        sort_by="timestamp",
        sort_order="desc",
    )
    csv_data = audit_service.generate_csv(logs)
    return PlainTextResponse(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=audit_logs.csv"},
    )


@router.get("/{log_id}", response_model=AuditLogResponse)
def get_audit_detail(log_id: str, db: Session = Depends(get_db)):
    """
    Retrieves details of a single audit log entry.
    """
    log = db.query(audit_service.get_logs(db)[0][0].__class__).filter_by(id=log_id).first()
    # Or query model directly
    from app.models.audit_log import AuditLog
    log = db.query(AuditLog).filter(AuditLog.id == log_id).first()
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audit log entry '{log_id}' not found."
        )
    return log
