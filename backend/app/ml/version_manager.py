# backend/app/ml/version_manager.py

import os
import logging
from pathlib import Path
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.model_version import ModelVersion
from app.ml.model_registry import model_registry

logger = logging.getLogger("app.ml.version_manager")

MODEL_DIR = Path("app/ml/model_registry")
MAX_VERSIONS = 5  # Configurable number of latest models to retain on disk/DB


class VersionManager:
    def list_versions(self, db: Session) -> List[ModelVersion]:
        """
        Retrieves all model versions sorted by training timestamp.
        """
        return db.query(ModelVersion).order_by(ModelVersion.trained_at.desc()).all()

    def get_version(self, db: Session, version: str) -> Optional[ModelVersion]:
        """
        Retrieves a single model version by name.
        """
        return db.query(ModelVersion).filter(ModelVersion.version == version).first()

    def activate_version(self, db: Session, version: str) -> Optional[ModelVersion]:
        """
        Sets a model version as the active one and deactivates all others.
        Forces the model registry to reload the active model.
        """
        target = db.query(ModelVersion).filter(ModelVersion.version == version).first()
        if not target:
            return None

        # Deactivate all
        db.query(ModelVersion).update({ModelVersion.is_active: False})
        
        # Activate target
        target.is_active = True
        db.commit()
        db.refresh(target)

        # Force model reload
        model_registry.load_active_model()
        logger.info(f"Model version '{version}' is now active.")
        return target

    def delete_version(self, db: Session, version: str) -> bool:
        """
        Deletes a model version from DB and removes its physical files.
        Cannot delete the active model version.
        """
        target = db.query(ModelVersion).filter(ModelVersion.version == version).first()
        if not target:
            return False

        if target.is_active:
            logger.warning(f"Cannot delete active version '{version}'. Deactivation required first.")
            return False

        # Remove physical files
        try:
            path = Path(target.model_path)
            if path.exists():
                path.unlink()
            
            # If there's an associated .cbm file, remove it too
            cbm_path = path.with_suffix(".cbm")
            if cbm_path.exists():
                cbm_path.unlink()
        except Exception as e:
            logger.error(f"Error removing files for model '{version}': {e}")

        # Delete database record
        db.delete(target)
        db.commit()
        logger.info(f"Model version '{version}' successfully deleted.")
        return True

    def prune_old_versions(self, db: Session):
        """
        Prunes older versions, retaining only the active one and the latest MAX_VERSIONS.
        """
        versions = db.query(ModelVersion).order_by(ModelVersion.trained_at.desc()).all()
        if len(versions) <= MAX_VERSIONS:
            return

        # Keep active version and up to MAX_VERSIONS newest versions
        keep_ids = set()
        active_version = None

        for idx, ver in enumerate(versions):
            if ver.is_active:
                active_version = ver
                keep_ids.add(ver.version_id)
            if len(keep_ids) < MAX_VERSIONS:
                keep_ids.add(ver.version_id)

        # Delete everything else
        for ver in versions:
            if ver.version_id not in keep_ids:
                logger.info(f"Pruning old model version '{ver.version}'")
                try:
                    path = Path(ver.model_path)
                    if path.exists():
                        path.unlink()
                    cbm_path = path.with_suffix(".cbm")
                    if cbm_path.exists():
                        cbm_path.unlink()
                except Exception as e:
                    logger.error(f"Failed to delete pruned files for '{ver.version}': {e}")
                
                db.delete(ver)

        db.commit()


version_manager = VersionManager()
