# backend/app/api/model_routes.py

import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.model_version_schema import ModelVersionResponse
from app.ml.version_manager import version_manager
from app.ml.training_jobs import run_retrain_job_async, get_retrain_status

logger = logging.getLogger("app.api.model_routes")

router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning Retraining & Model Versioning"],
)


@router.post("/retrain", status_code=status.HTTP_202_ACCEPTED)
def retrain_model():
    """
    Triggers a background model retraining job.
    """
    run_retrain_job_async()
    return {"status": "retraining started", "detail": "The retraining job has been triggered in the background."}


@router.get("/retrain/status")
def get_retraining_status():
    """
    Gets the status and results of the latest model retraining job.
    """
    return get_retrain_status()


@router.get("/models", response_model=List[ModelVersionResponse])
def get_all_models(db: Session = Depends(get_db)):
    """
    Lists all trained model versions.
    """
    return version_manager.list_versions(db)


@router.get("/models/{version}", response_model=ModelVersionResponse)
def get_model_details(version: str, db: Session = Depends(get_db)):
    """
    Retrieves metadata and metrics for a specific model version.
    """
    model_ver = version_manager.get_version(db, version)
    if not model_ver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model version '{version}' not found."
        )
    return model_ver


@router.post("/models/{version}/activate", response_model=ModelVersionResponse)
def activate_model_version(version: str, db: Session = Depends(get_db)):
    """
    Activates a specific model version and loads it for active inference.
    """
    model_ver = version_manager.activate_version(db, version)
    if not model_ver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Model version '{version}' not found."
        )
    return model_ver


@router.delete("/models/{version}")
def delete_model_version(version: str, db: Session = Depends(get_db)):
    """
    Deletes a specific inactive model version from DB and disk.
    """
    success = version_manager.delete_version(db, version)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to delete model version '{version}'. Check if it exists and is not currently active."
        )
    return {"status": "success", "detail": f"Model version '{version}' deleted successfully."}
