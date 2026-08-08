# backend/app/core/exceptions.py

from fastapi import HTTPException, status


class NexoraBaseException(Exception):
    """Base exception class for Nexora platform."""
    pass


class DatabaseConnectionError(NexoraBaseException):
    """Raised when the database connection fails."""
    pass


class Neo4jConnectionError(NexoraBaseException):
    """Raised when Neo4j connection fails."""
    pass


class GraphBuildError(NexoraBaseException):
    """Raised when graph build operation fails."""
    pass


class MLModelError(NexoraBaseException):
    """Raised when ML model prediction fails."""
    pass


# ─── HTTP Exception Factories ─────────────────────────────────────────────────

def not_found_error(resource: str, resource_id: str = "") -> HTTPException:
    detail = f"{resource} not found."
    if resource_id:
        detail = f"{resource} with ID '{resource_id}' not found."
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=detail,
    )


def bad_request_error(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=message,
    )


def unauthorized_error(message: str = "Authentication required.") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def forbidden_error(message: str = "Insufficient permissions.") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=message,
    )


def conflict_error(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=message,
    )


def internal_error(message: str = "An internal server error occurred.") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=message,
    )


def service_unavailable_error(service: str = "Service") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=f"{service} is currently unavailable. Please try again later.",
    )


def invalid_transition_error(current: str, target: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"Invalid status transition from '{current}' to '{target}'.",
    )
