from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db

from app.models.transaction import Transaction
from app.models.risk_score import RiskScore
from app.models.case import Case
from app.models.alert import Alert
from datetime import datetime, timedelta
from app.models.notification import Notification
import uuid

from app.models.investigation_log import InvestigationLog


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
):

    total_transactions = (
        db.query(Transaction)
        .count()
    )

    flagged_transactions = (
        db.query(RiskScore)
        .filter(
            RiskScore.is_flagged == True
        )
        .count()
    )

    open_cases = (
        db.query(Case)
        .filter(
            Case.status == "OPEN"
        )
        .count()
    )

    high_priority_cases = (
        db.query(Case)
        .filter(
            Case.priority.in_(
                ["HIGH", "CRITICAL"]
            )
        )
        .count()
    )

    resolved_cases = (
        db.query(Case)
        .filter(
            Case.status == "RESOLVED"
        )
        .count()
    )

    open_alerts = (
        db.query(Alert)
        .filter(
            Alert.status == "OPEN"
        )
        .count()
    )

    critical_alerts = (
        db.query(Alert)
        .filter(
            Alert.risk_level == "CRITICAL"
        )
        .count()
    )

    return {
        "total_transactions": total_transactions,
        "flagged_transactions": flagged_transactions,
        "open_cases": open_cases,
        "high_priority_cases": high_priority_cases,
        "resolved_cases": resolved_cases,
        "open_alerts": open_alerts,
        "critical_alerts": critical_alerts,
    }
@router.get("/investigator-performance")
def investigator_performance(
    db: Session = Depends(get_db),
):

    cases = db.query(Case).all()

    performance = {}

    for case in cases:

        investigator = (
            case.assigned_to
            if case.assigned_to
            else "UNASSIGNED"
        )

        if investigator not in performance:

            performance[investigator] = {
                "assigned_cases": 0,
                "resolved_cases": 0,
                "open_cases": 0,
            }

        performance[investigator]["assigned_cases"] += 1

        if case.status == "RESOLVED":

            performance[investigator]["resolved_cases"] += 1

        else:

            performance[investigator]["open_cases"] += 1

    return performance

@router.get("/investigator-summary")
def investigator_summary(
    db: Session = Depends(get_db),
):

    cases = db.query(Case).all()

    investigators = {}

    for case in cases:

        name = (
            case.assigned_to
            if case.assigned_to
            else "UNASSIGNED"
        )

        if name not in investigators:

            investigators[name] = {
                "resolved": 0,
                "assigned": 0,
            }

        investigators[name]["assigned"] += 1

        if case.status == "RESOLVED":

            investigators[name]["resolved"] += 1

    top_investigator = None
    top_resolved = -1

    for name, stats in investigators.items():

        if stats["resolved"] > top_resolved:

            top_resolved = stats["resolved"]
            top_investigator = name

    return {
        "total_investigators": len(investigators),
        "top_investigator": top_investigator,
        "resolved_cases": top_resolved,
        "investigator_stats": investigators,
    }

@router.get("/sla-metrics")
def sla_metrics(
    db: Session = Depends(get_db),
):

    open_cases = (
        db.query(Case)
        .filter(
            Case.status != "RESOLVED"
        )
        .all()
    )

    breached_sla = 0
    within_sla = 0

    sla_limit = timedelta(hours=24)

    for case in open_cases:

        case_age = (
            datetime.utcnow()
            - case.created_at
        )

        if case_age >= sla_limit:
            breached_sla += 1
        else:
            within_sla += 1

    return {
        "within_sla": within_sla,
        "breached_sla": breached_sla,
        "total_open_cases": len(open_cases),
        "sla_hours": 24,
    }

@router.post("/auto-escalate")
def auto_escalate_cases(
    db: Session = Depends(get_db),
):

    open_cases = (
        db.query(Case)
        .filter(
            Case.status != "RESOLVED"
        )
        .all()
    )

    escalated_cases = []

    sla_limit = timedelta(hours=24)

    for case in open_cases:

        case_age = (
            datetime.utcnow()
            - case.created_at
        )

        if (
            case_age >= sla_limit
            and case.status != "ESCALATED"
        ):

            case.status = "ESCALATED"

            log = InvestigationLog(
                log_id=str(uuid.uuid4()),
                case_id=case.case_id,
                investigator="SYSTEM",
                action="ESCALATED",
                notes="Case breached SLA",
            )

            alert = Alert(
                alert_id=str(uuid.uuid4()),
                transaction_id=case.transaction_id,
                risk_level="HIGH",
                message="Case automatically escalated due to SLA breach",
                status="OPEN",
            )
            notification = Notification(
            notification_id=str(uuid.uuid4()),
            notification_type="EMAIL",
            recipient="fraud-team@nexora.com",
            message=(
                f"Case {case.case_id} "
                f"was automatically escalated "
                f"due to SLA breach."
            ),
            status="PENDING",
            )

            db.add(log)
            db.add(alert)
            db.add(notification)

            escalated_cases.append(
                case.case_id
            )

    db.commit()

    return {
        "escalated_cases": escalated_cases,
        "count": len(escalated_cases),
    }



@router.get("/chart-data")
def chart_data(
    db: Session = Depends(get_db),
):
    # Status Distribution
    status_distribution = (
        db.query(
            Case.status,
            func.count(Case.case_id)
        )
        .group_by(Case.status)
        .all()
    )

    # Priority Distribution
    priority_distribution = (
        db.query(
            Case.priority,
            func.count(Case.case_id)
        )
        .group_by(Case.priority)
        .all()
    )

    # Investigator Workload
    investigator_workload = (
        db.query(
            Case.assigned_to,
            func.count(Case.case_id)
        )
        .group_by(Case.assigned_to)
        .all()
    )

    # Resolution Distribution
    resolution_distribution = (
        db.query(
            Case.status,
            func.count(Case.case_id)
        )
        .filter(
            Case.status.in_(
                [
                    "RESOLVED",
                    "FALSE_POSITIVE",
                    "ESCALATED",
                ]
            )
        )
        .group_by(Case.status)
        .all()
    )

    return {
        "status_distribution": [
            {
                "status": status,
                "count": count,
            }
            for status, count in status_distribution
        ],

        "priority_distribution": [
            {
                "priority": priority,
                "count": count,
            }
            for priority, count in priority_distribution
        ],

        "investigator_workload": [
            {
                "investigator": investigator or "UNASSIGNED",
                "count": count,
            }
            for investigator, count in investigator_workload
        ],

        "resolution_distribution": [
            {
                "status": status,
                "count": count,
            }
            for status, count in resolution_distribution
        ],
    }