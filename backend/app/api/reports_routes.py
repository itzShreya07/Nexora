import csv
from io import StringIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.transaction import Transaction
from app.models.case import Case
from app.models.alert import Alert
from app.models.notification import Notification

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


@router.get("/transactions")
def export_transactions(
    db: Session = Depends(get_db),
):
    output = StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Transaction ID",
        "Customer ID",
        "Account ID",
        "Amount",
        "Transaction Type",
        "Status",
    ])

    transactions = db.query(Transaction).all()

    for t in transactions:
        writer.writerow([
            t.transaction_id,
            t.customer_id,
            t.account_id,
            t.amount,
            t.transaction_type,
            t.status,
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=transactions_report.csv"
        },
    )


@router.get("/cases")
def export_cases(
    db: Session = Depends(get_db),
):
    output = StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Case ID",
        "Transaction ID",
        "Priority",
        "Status",
        "Assigned To",
        "Created At",
    ])

    cases = db.query(Case).all()

    for c in cases:
        writer.writerow([
            c.case_id,
            c.transaction_id,
            c.priority,
            c.status,
            c.assigned_to,
            c.created_at,
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=cases_report.csv"
        },
    )


@router.get("/alerts")
def export_alerts(
    db: Session = Depends(get_db),
):
    output = StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Alert ID",
        "Transaction ID",
        "Risk Level",
        "Message",
        "Status",
    ])

    alerts = db.query(Alert).all()

    for a in alerts:
        writer.writerow([
            a.alert_id,
            a.transaction_id,
            a.risk_level,
            a.message,
            a.status,
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=alerts_report.csv"
        },
    )


@router.get("/notifications")
def export_notifications(
    db: Session = Depends(get_db),
):
    output = StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Notification ID",
        "Type",
        "Recipient",
        "Message",
        "Status",
        "Created At",
    ])

    notifications = (
        db.query(Notification).all()
    )

    for n in notifications:
        writer.writerow([
            n.notification_id,
            n.notification_type,
            n.recipient,
            n.message,
            n.status,
            n.created_at,
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=notifications_report.csv"
        },
    )