# backend/app/ml/model_registry.py

import logging
from pathlib import Path
from joblib import load
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.model_version import ModelVersion

logger = logging.getLogger("app.ml.model_registry")

MODEL_DIR = Path("app/ml/model_registry")
MODEL_DIR.mkdir(parents=True, exist_ok=True)


class ModelRegistry:
    def __init__(self):
        self._active_model = None
        self._active_version = None
        self.load_active_model()

    def load_active_model(self):
        """
        Queries PostgreSQL for the active model version and loads it.
        Falls back to default files if none is set as active.
        """
        db = SessionLocal()
        try:
            active_ver = db.query(ModelVersion).filter(ModelVersion.is_active == True).first() # noqa: E712
            if active_ver:
                path = Path(active_ver.model_path)
                if path.exists():
                    self._active_model = load(path)
                    self._active_version = active_ver.version
                    logger.info(f"Loaded active model version '{active_ver.version}' from {path}")
                    return
                else:
                    logger.warning(f"Active model path {path} not found on disk.")

            # Fallback to local files
            for filename in ["fraud_model_v2.joblib", "fraud_model_v1.joblib"]:
                path = MODEL_DIR / filename
                if path.exists():
                    self._active_model = load(path)
                    self._active_version = filename.split(".")[0]
                    logger.info(f"Fallback: Loaded model {filename} from {path}")
                    return

            self._active_model = None
            self._active_version = "None"
            logger.warning("No model found in database registry or fallback directory.")
        except Exception as e:
            logger.error(f"Error loading active model: {e}")
            self._active_model = None
            self._active_version = "None"
        finally:
            db.close()

    def get_active_model(self):
        """
        Returns the loaded active model instance.
        """
        if self._active_model is None:
            self.load_active_model()
        return self._active_model

    def get_active_version(self) -> str:
        """
        Returns the active model version name.
        """
        if self._active_version is None:
            self.load_active_model()
        return self._active_version


model_registry = ModelRegistry()
