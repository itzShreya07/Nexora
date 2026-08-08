# backend/app/ml/training_jobs.py

import logging
from threading import Thread
from typing import Dict, Any
from app.core.database import SessionLocal
from app.ml.retraining_service import retraining_service

logger = logging.getLogger("app.ml.training_jobs")

# Memory store for retrain job statuses
_JOB_STATUS: Dict[str, Any] = {
    "status": "IDLE",
    "last_run": None,
    "error": None,
}


def get_retrain_status() -> Dict[str, Any]:
    """
    Returns the current status of the background model retraining job.
    """
    return _JOB_STATUS


def run_retrain_job_async():
    """
    Spawns a background thread to run the model retraining process safely.
    """
    if _JOB_STATUS["status"] == "RUNNING":
        logger.warning("Retraining job already in progress. Skipping duplicate call.")
        return

    _JOB_STATUS["status"] = "RUNNING"
    _JOB_STATUS["error"] = None

    def task():
        db = SessionLocal()
        try:
            result = retraining_service.retrain_model(db)
            _JOB_STATUS["status"] = "SUCCESS"
            _JOB_STATUS["last_run"] = result
            logger.info(f"Background retraining job finished successfully: {result}")
        except Exception as e:
            _JOB_STATUS["status"] = "FAILED"
            _JOB_STATUS["error"] = str(e)
            logger.error(f"Background retraining job failed: {e}", exc_info=True)
        finally:
            db.close()

    thread = Thread(target=task, daemon=True)
    thread.start()
    logger.info("Retraining job triggered successfully in background thread.")
