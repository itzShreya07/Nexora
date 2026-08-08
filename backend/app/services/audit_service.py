# backend/app/services/audit_service.py

import csv
import uuid
import io
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, or_, desc, asc

from app.models.audit_log import AuditLog
from app.schemas.audit_schema import AuditLogCreate

logger = logging.getLogger("app.services.audit_service")


class AuditService:
    def log_action(
        self,
        db: Session,
        action: str,
        user_id: Optional[str] = None,
        username: Optional[str] = None,
        role: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        status: str = "SUCCESS",
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        request_method: Optional[str] = None,
        request_path: Optional[str] = None,
        metadata_json: Optional[Dict[str, Any]] = None,
        duration_ms: Optional[int] = None,
    ) -> AuditLog:
        """
        Creates and persists an audit log record.
        """
        log_entry = AuditLog(
            id=str(uuid.uuid4()),
            timestamp=datetime.utcnow(),
            user_id=user_id,
            username=username,
            role=role,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            status=status,
            ip_address=ip_address,
            user_agent=user_agent,
            request_method=request_method,
            request_path=request_path,
            metadata_json=metadata_json or {},
            duration_ms=duration_ms,
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        return log_entry

    def get_logs(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 50,
        search: Optional[str] = None,
        user_id: Optional[str] = None,
        role: Optional[str] = None,
        action: Optional[str] = None,
        entity_type: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        sort_by: str = "timestamp",
        sort_order: str = "desc",
    ) -> Tuple[List[AuditLog], int]:
        """
        Retrieves filtered, paginated, and sorted audit logs alongside total counts.
        """
        query = db.query(AuditLog)

        # Filters
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        if role:
            query = query.filter(AuditLog.role == role)
        if action:
            query = query.filter(AuditLog.action == action)
        if entity_type:
            query = query.filter(AuditLog.entity_type == entity_type)
        if status:
            query = query.filter(AuditLog.status == status.upper())
        if start_date:
            query = query.filter(AuditLog.timestamp >= start_date)
        if end_date:
            query = query.filter(AuditLog.timestamp <= end_date)

        # Full-text search on action, username, path, entity_type, entity_id
        if search:
            search_clause = f"%{search}%"
            query = query.filter(
                or_(
                    AuditLog.action.ilike(search_clause),
                    AuditLog.username.ilike(search_clause),
                    AuditLog.request_path.ilike(search_clause),
                    AuditLog.entity_type.ilike(search_clause),
                    AuditLog.entity_id.ilike(search_clause),
                )
            )

        # Sorting
        sort_field = getattr(AuditLog, sort_by, AuditLog.timestamp)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_field))
        else:
            query = query.order_by(desc(sort_field))

        total_count = query.count()
        results = query.offset(skip).limit(limit).all()

        return results, total_count

    def get_stats(self, db: Session) -> Dict[str, Any]:
        """
        Compiles high-level statistical summaries.
        """
        total = db.query(func.count(AuditLog.id)).scalar() or 0
        success = db.query(func.count(AuditLog.id)).filter(AuditLog.status == "SUCCESS").scalar() or 0
        failed = db.query(func.count(AuditLog.id)).filter(AuditLog.status == "FAILED").scalar() or 0

        # Action breakdown
        actions = db.query(AuditLog.action, func.count(AuditLog.id)).group_by(AuditLog.action).all()
        action_breakdown = {act: count for act, count in actions}

        # Role breakdown
        roles = db.query(AuditLog.role, func.count(AuditLog.id)).group_by(AuditLog.role).all()
        role_breakdown = {r if r else "UNKNOWN": count for r, count in roles}

        return {
            "total_logs": total,
            "success_count": success,
            "failed_count": failed,
            "by_action": action_breakdown,
            "by_role": role_breakdown,
        }

    def generate_csv(self, logs: List[AuditLog]) -> str:
        """
        Exports a list of audit logs into a CSV string.
        """
        output = io.StringIO()
        writer = csv.writer(output)

        # Write CSV Headers
        writer.writerow([
            "ID", "Timestamp (UTC)", "User ID", "Username", "Role",
            "Action", "Entity Type", "Entity ID", "Status",
            "IP Address", "Request Method", "Request Path", "Duration (ms)"
        ])

        # Write Data rows
        for log in logs:
            writer.writerow([
                log.id,
                log.timestamp.isoformat() if log.timestamp else "",
                log.user_id or "",
                log.username or "",
                log.role or "",
                log.action,
                log.entity_type or "",
                log.entity_id or "",
                log.status,
                log.ip_address or "",
                log.request_method or "",
                log.request_path or "",
                log.duration_ms or ""
            ])

        return output.getvalue()


audit_service = AuditService()
