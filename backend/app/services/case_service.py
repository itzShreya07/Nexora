# backend/app/services/case_service.py

import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models.case import Case
from app.models.investigation_log import InvestigationLog
from app.models.notification import Notification
from app.models.alert import Alert
from app.core.constants import SLA_HOURS

logger = logging.getLogger("app.services.case_service")


class CaseService:
    """
    Service layer for Case Management lifecycle operations.
    Handles case creation, assignment, status transitions, SLA monitoring, and escalation.
    """

    def get_cases(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 50,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        assigned_to: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Returns paginated cases with optional filters.
        """
        query = db.query(Case)

        if status:
            query = query.filter(Case.status == status)
        if priority:
            query = query.filter(Case.priority == priority)
        if assigned_to:
            query = query.filter(Case.assigned_to == assigned_to)

        total = query.count()
        cases = query.order_by(Case.created_at.desc()).offset(skip).limit(limit).all()

        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "cases": cases,
        }

    def create_case(
        self,
        db: Session,
        transaction_id: str,
        risk_score_id: str,
        priority: str = "MEDIUM",
    ) -> Case:
        """
        Creates a new investigation case for a flagged transaction.
        """
        case = Case(
            case_id=str(uuid.uuid4()),
            transaction_id=transaction_id,
            risk_score_id=risk_score_id,
            priority=priority,
            status="OPEN",
        )
        db.add(case)

        # Auto-create opening log entry
        log = InvestigationLog(
            log_id=str(uuid.uuid4()),
            case_id=case.case_id,
            investigator="SYSTEM",
            action="OPEN",
            notes=f"Case automatically opened for {priority} risk transaction.",
        )
        db.add(log)
        db.commit()
        db.refresh(case)

        logger.info(f"Case {case.case_id} created for transaction {transaction_id} [{priority}]")
        return case

    def assign_case(
        self,
        db: Session,
        case_id: str,
        investigator: str,
        notes: str = "",
    ) -> Optional[Case]:
        """
        Assigns a case to an investigator.
        """
        case = db.query(Case).filter(Case.case_id == case_id).first()
        if not case:
            return None

        case.assigned_to = investigator
        if case.status == "OPEN":
            case.status = "ASSIGNED"

        log = InvestigationLog(
            log_id=str(uuid.uuid4()),
            case_id=case_id,
            investigator=investigator,
            action="ASSIGNED",
            notes=notes or f"Case assigned to {investigator}",
        )
        db.add(log)
        db.commit()
        db.refresh(case)
        return case

    def add_note(
        self,
        db: Session,
        case_id: str,
        investigator: str,
        notes: str,
    ) -> Optional[InvestigationLog]:
        """
        Adds an investigation note to a case timeline.
        """
        case = db.query(Case).filter(Case.case_id == case_id).first()
        if not case:
            return None

        log = InvestigationLog(
            log_id=str(uuid.uuid4()),
            case_id=case_id,
            investigator=investigator,
            action="NOTE",
            notes=notes,
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    def get_timeline(self, db: Session, case_id: str) -> List[InvestigationLog]:
        """
        Returns the full investigation timeline for a case.
        """
        return (
            db.query(InvestigationLog)
            .filter(InvestigationLog.case_id == case_id)
            .order_by(InvestigationLog.created_at.asc())
            .all()
        )

    def auto_escalate_sla_breaches(self, db: Session) -> List[str]:
        """
        Automatically escalates all open cases that have breached the SLA window.
        Returns list of escalated case_ids.
        """
        sla_threshold = datetime.utcnow() - timedelta(hours=SLA_HOURS)

        breached_cases = (
            db.query(Case)
            .filter(
                Case.status.notin_(["RESOLVED", "FALSE_POSITIVE", "ESCALATED"]),
                Case.created_at <= sla_threshold,
            )
            .all()
        )

        escalated_ids = []

        for case in breached_cases:
            case.status = "ESCALATED"

            log = InvestigationLog(
                log_id=str(uuid.uuid4()),
                case_id=case.case_id,
                investigator="SYSTEM",
                action="ESCALATED",
                notes=f"Case automatically escalated after breaching {SLA_HOURS}-hour SLA.",
            )

            alert = Alert(
                alert_id=str(uuid.uuid4()),
                transaction_id=case.transaction_id,
                risk_level="HIGH",
                message=f"Case {case.case_id} auto-escalated due to SLA breach",
                status="OPEN",
            )

            notification = Notification(
                notification_id=str(uuid.uuid4()),
                notification_type="SYSTEM",
                recipient="fraud-team@nexora.com",
                message=f"Case {case.case_id} exceeded {SLA_HOURS}-hour SLA and was escalated automatically.",
                status="PENDING",
            )

            db.add(log)
            db.add(alert)
            db.add(notification)
            escalated_ids.append(case.case_id)

        if escalated_ids:
            db.commit()
            logger.info(f"SLA escalation: {len(escalated_ids)} case(s) escalated: {escalated_ids}")

        return escalated_ids


case_service = CaseService()
