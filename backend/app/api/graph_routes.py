# backend/app/api/graph_routes.py

import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.graph.graph_builder import build_graph_from_database
from app.services.graph_service import graph_service

logger = logging.getLogger("app.api.graph_routes")

router = APIRouter(
    prefix="/graph",
    tags=["Graph Intelligence"],
)


@router.post("/build")
def build_graph():
    logger.info("POST /graph/build endpoint reached")
    result = build_graph_from_database()
    return result


@router.get("/health")
def get_graph_health():
    """
    Returns Neo4j connection health, status, and node/relationship count statistics.
    """
    return graph_service.get_health()


@router.get("/subnetwork/{account_id}")
def get_account_subnetwork(
    account_id: str,
    depth: int = Query(2, ge=1, le=3, description="Traversal depth range (1 to 3)"),
):
    """
    Retrieves subnetwork graph neighborhood around an account up to a specified depth.
    Formatted for interactive frontend graph canvas visualizations.
    """
    if not account_id or not account_id.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="account_id must not be empty.",
        )
    return graph_service.get_subnetwork(account_id.strip(), depth=depth)


@router.get("/mule-rings")
def get_mule_rings():
    """
    Retrieves money mule candidate accounts, risk scores, and supporting metrics.
    """
    return graph_service.get_mule_rings()


@router.get("/cycles")
def get_transaction_cycles():
    """
    Retrieves detected circular fund routing loops across the transaction graph.
    """
    return graph_service.get_cycles()


@router.get("/community/{customer_id}")
def get_customer_community(customer_id: str):
    """
    Retrieves shared device/IP community statistics for a specified customer ID.
    """
    if not customer_id or not customer_id.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="customer_id must not be empty.",
        )
    return graph_service.get_community(customer_id.strip())


@router.get("/features/{transaction_id}")
def get_transaction_graph_features(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    """
    Retrieves extracted graph risk features for a transaction.
    Raises HTTP 404 if the transaction_id does not exist in PostgreSQL.
    """
    if not transaction_id or not transaction_id.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="transaction_id must not be empty.",
        )

    features = graph_service.get_transaction_features(db, transaction_id.strip())
    if features is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction with ID '{transaction_id}' not found.",
        )

    return {
        "transaction_id": transaction_id,
        "graph_features": features,
    }
