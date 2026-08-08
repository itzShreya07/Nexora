# backend/app/middleware/audit_middleware.py

import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.services.audit_service import audit_service

logger = logging.getLogger("app.middleware.audit_middleware")


class AuditLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        # Ignore docs/redoc/openapi endpoints
        path = request.url.path
        if path.startswith("/docs") or path.startswith("/redoc") or path.startswith("/openapi.json"):
            return await call_next(request)

        # Get IP and User-Agent
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        
        # Extract user context from JWT token
        user_id = None
        username = None
        role = None

        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            payload = decode_access_token(token)
            if payload:
                user_id = payload.get("sub")
                # DEMO_USERS usually store username/role in token payload
                username = payload.get("username") or payload.get("sub")
                role = payload.get("role")

        # Map routes to action definitions
        action = None
        entity_type = None
        entity_id = None

        method = request.method

        if path.startswith("/auth/login") and method == "POST":
            action = "USER_LOGIN"
            entity_type = "USER"
        elif path.startswith("/auth/logout"):
            action = "USER_LOGOUT"
            entity_type = "USER"
        elif path.startswith("/transactions"):
            entity_type = "TRANSACTION"
            if method == "POST":
                action = "TRANSACTION_CREATION"
            elif method in ["PUT", "PATCH"]:
                action = "TRANSACTION_UPDATE"
            elif method == "DELETE":
                action = "TRANSACTION_DELETE"
        elif path.startswith("/fraud/predict") and method == "POST":
            action = "FRAUD_PREDICTION_REQUEST"
            entity_type = "ML_MODEL"
        elif path.startswith("/graph/build"):
            action = "GRAPH_BUILD"
            entity_type = "GRAPH"
        elif path.startswith("/graph/subnetwork"):
            action = "GRAPH_QUERY_SUBNETWORK"
            entity_type = "GRAPH"
        elif path.startswith("/graph/mule-rings"):
            action = "GRAPH_QUERY_MULE_RINGS"
            entity_type = "GRAPH"
        elif path.startswith("/graph/cycles"):
            action = "GRAPH_QUERY_CYCLES"
            entity_type = "GRAPH"
        elif path.startswith("/graph/community"):
            action = "GRAPH_QUERY_COMMUNITY"
            entity_type = "GRAPH"
        elif path.startswith("/feedback") and method == "POST":
            action = "INVESTIGATOR_FEEDBACK_SUBMISSION"
            entity_type = "FEEDBACK"
        elif path.startswith("/cases"):
            entity_type = "CASE"
            if method == "POST":
                action = "CASE_CREATION"
            elif method in ["PUT", "PATCH"]:
                if "close" in path or "resolve" in path:
                    action = "CASE_CLOSE"
                else:
                    action = "CASE_UPDATE"
        elif path.startswith("/alerts"):
            entity_type = "ALERT"
            if method in ["POST", "PUT", "PATCH"]:
                action = "ALERT_ACKNOWLEDGEMENT"
        elif path.startswith("/ml/retrain") and method == "POST":
            action = "MODEL_RETRAINING_TRIGGER"
            entity_type = "ML_MODEL"
        elif path.startswith("/ml/models") and "activate" in path and method == "POST":
            action = "MODEL_ACTIVATION"
            entity_type = "ML_MODEL"
            # Get version name from path segment
            parts = path.split("/")
            if len(parts) >= 4:
                entity_id = parts[3]
        elif path.startswith("/admin"):
            action = "ADMIN_ACTION"
            entity_type = "SYSTEM"

        # Measure duration
        start_time = time.time()
        
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            # System error execution path
            duration_ms = int((time.time() - start_time) * 1000)
            db = SessionLocal()
            try:
                # Log internal failures
                audit_service.log_action(
                    db=db,
                    action=action or f"SYSTEM_ERROR_{method}_{path}",
                    user_id=user_id,
                    username=username,
                    role=role,
                    entity_type=entity_type or "SYSTEM",
                    entity_id=entity_id,
                    status="FAILED",
                    ip_address=ip_address,
                    user_agent=user_agent,
                    request_method=method,
                    request_path=path,
                    metadata_json={"error": str(e)},
                    duration_ms=duration_ms,
                )
            except Exception as le:
                logger.error(f"Audit log failed: {le}")
            finally:
                db.close()
            raise e

        duration_ms = int((time.time() - start_time) * 1000)

        # Log system health checks that fail
        if path.startswith("/health") and status_code != 200:
            action = "SYSTEM_HEALTH_FAILURE"
            entity_type = "SYSTEM"
        
        # Log auth failures (login 401)
        if path.startswith("/auth/login") and status_code == 401:
            action = "AUTHENTICATION_FAILURE"
            status = "FAILED"
        else:
            status = "SUCCESS" if status_code < 400 else "FAILED"

        # Record audit if an action was identified
        if action:
            db = SessionLocal()
            try:
                audit_service.log_action(
                    db=db,
                    action=action,
                    user_id=user_id,
                    username=username,
                    role=role,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    status=status,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    request_method=method,
                    request_path=path,
                    metadata_json={"status_code": status_code},
                    duration_ms=duration_ms,
                )
            except Exception as le:
                logger.error(f"Audit log failed: {le}")
            finally:
                db.close()

        return response
