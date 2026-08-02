# backend/app/graph/graph_builder.py

import logging
from datetime import datetime
from typing import Any, Dict, Optional

from app.core.database import SessionLocal
from app.graph.neo4j_client import neo4j_client
from app.models.account import Account
from app.models.customer import Customer
from app.models.device import Device
from app.models.merchant import Merchant
from app.models.transaction import Transaction

logger = logging.getLogger("app.graph.graph_builder")


def sync_customer(session: Any, customer_data: Dict[str, Any]) -> None:
    """
    Synchronizes a Customer node in Neo4j using MERGE.
    """
    cypher = """
    MERGE (c:Customer {customer_id: $customer_id})
    ON CREATE SET 
        c.full_name = $full_name,
        c.email = $email,
        c.phone = $phone,
        c.home_city = $home_city,
        c.home_state = $home_state,
        c.kyc_verified = $kyc_verified,
        c.created_at = $created_at
    ON MATCH SET
        c.full_name = coalesce($full_name, c.full_name),
        c.email = coalesce($email, c.email),
        c.phone = coalesce($phone, c.phone),
        c.home_city = coalesce($home_city, c.home_city),
        c.home_state = coalesce($home_state, c.home_state)
    """
    session.run(cypher, **customer_data)


def sync_account(session: Any, account_data: Dict[str, Any]) -> None:
    """
    Synchronizes an Account node in Neo4j using MERGE.
    """
    cypher = """
    MERGE (a:Account {account_id: $account_id})
    ON CREATE SET 
        a.account_number = $account_number,
        a.account_type = $account_type,
        a.balance = $balance,
        a.status = $status,
        a.created_at = $created_at
    ON MATCH SET
        a.balance = coalesce($balance, a.balance),
        a.status = coalesce($status, a.status)
    """
    session.run(cypher, **account_data)


def sync_merchant(session: Any, merchant_data: Dict[str, Any]) -> None:
    """
    Synchronizes a Merchant node in Neo4j using MERGE.
    """
    cypher = """
    MERGE (m:Merchant {merchant_id: $merchant_id})
    ON CREATE SET 
        m.merchant_name = $merchant_name,
        m.category = $category,
        m.city = $city,
        m.state = $state,
        m.risk_level = $risk_level,
        m.status = $status,
        m.created_at = $created_at
    ON MATCH SET
        m.merchant_name = coalesce($merchant_name, m.merchant_name),
        m.risk_level = coalesce($risk_level, m.risk_level)
    """
    session.run(cypher, **merchant_data)


def sync_device(session: Any, device_data: Dict[str, Any]) -> None:
    """
    Synchronizes a Device node in Neo4j using MERGE.
    """
    cypher = """
    MERGE (d:Device {device_id: $device_id})
    ON CREATE SET 
        d.device_type = $device_type,
        d.operating_system = $operating_system,
        d.is_trusted = $is_trusted,
        d.first_seen = $created_at,
        d.last_seen = $created_at
    ON MATCH SET
        d.last_seen = $created_at
    """
    session.run(cypher, **device_data)


def sync_ip_address(session: Any, ip_data: Dict[str, Any]) -> None:
    """
    Synchronizes an IPAddress node in Neo4j using MERGE.
    """
    cypher = """
    MERGE (ip:IPAddress {ip_address: $ip_address})
    ON CREATE SET 
        ip.first_seen = $created_at,
        ip.last_seen = $created_at,
        ip.is_proxy_or_vpn = false
    ON MATCH SET
        ip.last_seen = $created_at
    """
    session.run(cypher, **ip_data)


def build_graph_from_database() -> Dict[str, Any]:
    """
    Populate Neo4j from PostgreSQL for all transactions without deadlocks.
    """
    db = None
    neo_session = None
    success_count = 0
    error_count = 0
    try:
        logger.info("BUILD GRAPH STARTED")
        db = SessionLocal()
        neo_session = neo4j_client.get_session()
        
        if not neo_session:
            return {"status": "error", "message": "Neo4j unavailable"}
            
        transactions = db.query(Transaction).all()
        
        with neo_session:
            for txn in transactions:
                try:
                    txn_data = {
                        "transaction_id": txn.transaction_id,
                        "customer_id": txn.customer_id,
                        "account_id": txn.account_id,
                        "device_id": txn.device_id,
                        "merchant_id": txn.merchant_id,
                        "ip_address": txn.ip_address,
                        "beneficiary_account": txn.beneficiary_account,
                        "amount": float(txn.amount),
                        "transaction_type": txn.transaction_type,
                        "channel": txn.channel,
                        "city": txn.city,
                        "state": txn.state,
                        "is_international": txn.is_international,
                        "status": txn.status,
                        "created_at": txn.created_at.isoformat() if txn.created_at else datetime.utcnow().isoformat()
                    }
                    _sync_single(neo_session, db, txn_data)
                    success_count += 1
                except Exception as e:
                    logger.error(f"Failed to sync transaction {txn.transaction_id}: {e}")
                    error_count += 1
                    
        return {
            "status": "success",
            "transactions_processed": len(transactions),
            "success_count": success_count,
            "error_count": error_count,
        }
    except Exception as exc:
        logger.exception("Failed to build graph from database: %s", exc)
        return {
            "status": "error",
            "error": str(exc),
        }
    finally:
        if db is not None:
            db.close()


def sync_transaction_to_graph(txn_data: Dict[str, Any]) -> bool:
    """
    Background task function to synchronize a transaction and all its associated
    entities and relationships to Neo4j.
    
    Guaranteed never to throw an exception to the caller.
    """
    txn_id = txn_data.get("transaction_id")
    if not txn_id:
        logger.warning("sync_transaction_to_graph invoked with missing transaction_id.")
        return False

    try:
        neo_session = neo4j_client.get_session()
        if neo_session is None:
            logger.warning(f"Neo4j session unavailable. Skipping graph sync for transaction: {txn_id}")
            return False

        # Gather auxiliary metadata from PostgreSQL if available
        sql_db = SessionLocal()
        try:
            with neo_session:
                _sync_single(neo_session, sql_db, txn_data)
            return True
        finally:
            sql_db.close()
    except Exception as e:
        logger.error(f"Failed to synchronize transaction {txn_id} to Neo4j: {e}", exc_info=True)
        return False


def _sync_single(neo_session: Any, sql_db: Any, txn_data: Dict[str, Any]) -> None:
    txn_id = txn_data.get("transaction_id")
    customer_id = txn_data.get("customer_id")
    account_id = txn_data.get("account_id")
    device_id = txn_data.get("device_id")
    merchant_id = txn_data.get("merchant_id")
    ip_address = txn_data.get("ip_address")
    beneficiary_account = txn_data.get("beneficiary_account")
    created_at = txn_data.get("created_at") or datetime.utcnow().isoformat()

    # Query SQL models for rich property enrichment
    sql_cust = sql_db.query(Customer).filter(Customer.customer_id == customer_id).first() if customer_id else None
    sql_acc = sql_db.query(Account).filter(Account.account_id == account_id).first() if account_id else None
    sql_dev = sql_db.query(Device).filter(Device.device_id == device_id).first() if device_id else None
    sql_merch = sql_db.query(Merchant).filter(Merchant.merchant_id == merchant_id).first() if merchant_id else None

    # 1. Customer Node & Customer -> OWNS -> Account
    if customer_id:
        cust_params = {
            "customer_id": customer_id,
            "full_name": sql_cust.full_name if sql_cust else f"Customer {customer_id}",
            "email": sql_cust.email if sql_cust else f"{customer_id}@nexora.com",
            "phone": sql_cust.phone if sql_cust else "UNKNOWN",
            "home_city": sql_cust.home_city if sql_cust else txn_data.get("city", "UNKNOWN"),
            "home_state": sql_cust.home_state if sql_cust else txn_data.get("state", "UNKNOWN"),
            "kyc_verified": sql_cust.kyc_verified if sql_cust else True,
            "created_at": sql_cust.created_at.isoformat() if sql_cust and sql_cust.created_at else created_at,
        }
        sync_customer(neo_session, cust_params)

    # 2. Account Node
    if account_id:
        acc_params = {
            "account_id": account_id,
            "account_number": sql_acc.account_number if sql_acc else account_id,
            "account_type": sql_acc.account_type if sql_acc else "SAVINGS",
            "balance": float(sql_acc.balance) if sql_acc else 0.0,
            "status": sql_acc.status if sql_acc else "ACTIVE",
            "created_at": sql_acc.created_at.isoformat() if sql_acc and sql_acc.created_at else created_at,
        }
        sync_account(neo_session, acc_params)

        # Connect Customer -> OWNS -> Account
        if customer_id:
            owns_cypher = """
            MATCH (c:Customer {customer_id: $customer_id})
            MATCH (a:Account {account_id: $account_id})
            MERGE (c)-[r:OWNS]->(a)
            ON CREATE SET r.since = $created_at
            """
            neo_session.run(owns_cypher, customer_id=customer_id, account_id=account_id, created_at=created_at)

    # 3. Device Node & Customer -> USES_DEVICE -> Device
    if device_id:
        dev_params = {
            "device_id": device_id,
            "device_type": sql_dev.device_type if sql_dev else "MOBILE",
            "operating_system": sql_dev.operating_system if sql_dev else "ANDROID",
            "is_trusted": sql_dev.is_trusted if sql_dev else True,
            "created_at": created_at,
        }
        sync_device(neo_session, dev_params)

        if customer_id:
            uses_dev_cypher = """
            MATCH (c:Customer {customer_id: $customer_id})
            MATCH (d:Device {device_id: $device_id})
            MERGE (c)-[r:USES_DEVICE]->(d)
            ON CREATE SET r.first_used = $created_at, r.last_used = $created_at
            ON MATCH SET r.last_used = $created_at
            """
            neo_session.run(uses_dev_cypher, customer_id=customer_id, device_id=device_id, created_at=created_at)

    # 4. IP Address Node & Customer -> USES_IP -> IPAddress
    if ip_address:
        ip_params = {
            "ip_address": ip_address,
            "created_at": created_at,
        }
        sync_ip_address(neo_session, ip_params)

        if customer_id:
            uses_ip_cypher = """
            MATCH (c:Customer {customer_id: $customer_id})
            MATCH (ip:IPAddress {ip_address: $ip_address})
            MERGE (c)-[r:USES_IP]->(ip)
            ON CREATE SET r.first_seen = $created_at, r.last_seen = $created_at
            ON MATCH SET r.last_seen = $created_at
            """
            neo_session.run(uses_ip_cypher, customer_id=customer_id, ip_address=ip_address, created_at=created_at)

    # 5. Merchant Node (if provided)
    if merchant_id:
        merch_params = {
            "merchant_id": merchant_id,
            "merchant_name": sql_merch.merchant_name if sql_merch else f"Merchant {merchant_id}",
            "category": sql_merch.merchant_category if sql_merch else "RETAIL",
            "city": sql_merch.city if sql_merch else txn_data.get("city", "UNKNOWN"),
            "state": sql_merch.state if sql_merch else txn_data.get("state", "UNKNOWN"),
            "risk_level": sql_merch.risk_level if sql_merch else "LOW",
            "status": sql_merch.status if sql_merch else "ACTIVE",
            "created_at": sql_merch.created_at.isoformat() if sql_merch and sql_merch.created_at else created_at,
        }
        sync_merchant(neo_session, merch_params)

    # 6. Beneficiary Account Node (if provided)
    if beneficiary_account:
        ben_params = {
            "account_id": beneficiary_account,
            "account_number": beneficiary_account,
            "account_type": "EXTERNAL",
            "balance": 0.0,
            "status": "ACTIVE",
            "created_at": created_at,
        }
        sync_account(neo_session, ben_params)

    # 7. Transaction Node & Core Relationships
    txn_cypher = """
    MERGE (t:Transaction {transaction_id: $transaction_id})
    ON CREATE SET 
        t.amount = $amount,
        t.transaction_type = $transaction_type,
        t.channel = $channel,
        t.city = $city,
        t.state = $state,
        t.is_international = $is_international,
        t.status = $status,
        t.timestamp = $created_at

    WITH t
    MATCH (a:Account {account_id: $account_id})
    MERGE (a)-[r1:INITIATED]->(t)
    """
    neo_session.run(
        txn_cypher,
        transaction_id=txn_id,
        amount=float(txn_data.get("amount", 0.0)),
        transaction_type=txn_data.get("transaction_type", "UPI"),
        channel=txn_data.get("channel", "MOBILE_APP"),
        city=txn_data.get("city", "UNKNOWN"),
        state=txn_data.get("state", "UNKNOWN"),
        is_international=bool(txn_data.get("is_international", False)),
        status=txn_data.get("status", "SUCCESS"),
        created_at=created_at,
        account_id=account_id,
    )

    # Link Transaction -> USED_DEVICE -> Device
    if device_id:
        txn_dev_cypher = """
        MATCH (t:Transaction {transaction_id: $transaction_id})
        MATCH (d:Device {device_id: $device_id})
        MERGE (t)-[r:USED_DEVICE]->(d)
        ON CREATE SET r.timestamp = $created_at
        """
        neo_session.run(txn_dev_cypher, transaction_id=txn_id, device_id=device_id, created_at=created_at)

    # Link Transaction -> USED_IP -> IPAddress
    if ip_address:
        txn_ip_cypher = """
        MATCH (t:Transaction {transaction_id: $transaction_id})
        MATCH (ip:IPAddress {ip_address: $ip_address})
        MERGE (t)-[r:USED_IP]->(ip)
        ON CREATE SET r.timestamp = $created_at
        """
        neo_session.run(txn_ip_cypher, transaction_id=txn_id, ip_address=ip_address, created_at=created_at)

    # Link Transaction -> EXECUTED_AT -> Merchant (if merchant_id exists)
    if merchant_id:
        txn_merch_cypher = """
        MATCH (t:Transaction {transaction_id: $transaction_id})
        MATCH (m:Merchant {merchant_id: $merchant_id})
        MERGE (t)-[r:EXECUTED_AT]->(m)
        ON CREATE SET r.timestamp = $created_at
        """
        neo_session.run(txn_merch_cypher, transaction_id=txn_id, merchant_id=merchant_id, created_at=created_at)

    # Link Transaction -> SENT_TO -> Account (if beneficiary_account exists)
    if beneficiary_account:
        txn_ben_cypher = """
        MATCH (t:Transaction {transaction_id: $transaction_id})
        MATCH (b:Account {account_id: $beneficiary_account})
        MERGE (t)-[r:SENT_TO]->(b)
        ON CREATE SET r.amount = $amount, r.timestamp = $created_at
        """
        neo_session.run(
            txn_ben_cypher,
            transaction_id=txn_id,
            beneficiary_account=beneficiary_account,
            amount=float(txn_data.get("amount", 0.0)),
            created_at=created_at,
        )
