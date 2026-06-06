# app/rules/device_rule.py

from sqlalchemy.orm import Session

from app.models.device import Device
from app.models.transaction import Transaction


def evaluate_device_rule(
    db: Session,
    transaction: Transaction,
) -> dict:
    """
    Detect transactions from untrusted devices.
    """

    device = (
        db.query(Device)
        .filter(
            Device.device_id == transaction.device_id
        )
        .first()
    )

    if not device:
        return {
            "triggered": True,
            "score": 25,
            "rule": "UNKNOWN_DEVICE",
            "reason": "Device not found",
        }

    if not device.is_trusted:
        return {
            "triggered": True,
            "score": 15,
            "rule": "UNTRUSTED_DEVICE",
            "reason": "Transaction from untrusted device",
        }

    return {
        "triggered": False,
        "score": 0,
        "rule": "DEVICE",
        "reason": None,
    }