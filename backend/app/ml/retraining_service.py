# backend/app/ml/retraining_service.py

import os
import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any

import pandas as pd
from catboost import CatBoostClassifier
from joblib import dump
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.feedback import Feedback
from app.models.transaction import Transaction
from app.models.model_version import ModelVersion
from app.ml.training.dataset_loader import load_nexora_dataset
from app.ml.version_manager import version_manager
from app.features.feature_pipeline import build_feature_vector

logger = logging.getLogger("app.ml.retraining_service")

MODEL_DIR = Path("app/ml/model_registry")
MODEL_DIR.mkdir(parents=True, exist_ok=True)


class RetrainingService:
    def retrain_model(self, db: Session) -> Dict[str, Any]:
        """
        Ingests feedback labels from PostgreSQL, merges them with the base transaction dataset,
        trains a new CatBoost classifier model, and registers the version metrics.
        """
        logger.info("Initializing ML retraining process...")

        # 1. Load baseline synthetic dataset
        try:
            df = load_nexora_dataset()
        except Exception as e:
            logger.error(f"Failed to load baseline dataset: {e}")
            raise RuntimeError(f"Baseline dataset unavailable: {e}")

        # Ensure transaction_id is present as index/column
        if "transaction_id" not in df.columns:
            raise ValueError("Baseline dataset is missing transaction_id column.")

        # 2. Fetch feedback from DB
        feedbacks = db.query(Feedback).all()
        logger.info(f"Loaded {len(feedbacks)} investigator feedback labels from database.")

        # Build feedback map {transaction_id: is_fraud}
        # label: FRAUD -> 1, FALSE_POSITIVE -> 0, FALSE_NEGATIVE -> 1
        feedback_map = {}
        for fb in feedbacks:
            feedback_map[fb.transaction_id] = 1 if fb.label in ["FRAUD", "FALSE_NEGATIVE"] else 0

        # Update existing records or build feature vectors for new ones
        updated_count = 0
        inserted_count = 0

        # Convert baseline df into a dictionary keyed by transaction_id for fast lookup
        df_dict = df.to_dict(orient="records")
        indexed_data = {row["transaction_id"]: row for row in df_dict}

        for txn_id, label in feedback_map.items():
            if txn_id in indexed_data:
                # Update label in existing record
                indexed_data[txn_id]["is_fraud"] = label
                updated_count += 1
            else:
                # Retrieve transaction from DB to generate feature vector
                db_txn = db.query(Transaction).filter(Transaction.transaction_id == txn_id).first()
                if db_txn:
                    try:
                        feature_vector = build_feature_vector(db, db_txn)
                        feature_vector["transaction_id"] = txn_id
                        feature_vector["is_fraud"] = label
                        indexed_data[txn_id] = feature_vector
                        inserted_count += 1
                    except Exception as e:
                        logger.warning(f"Failed to extract features for transaction {txn_id}: {e}")

        logger.info(f"Retraining data alignment: updated {updated_count} baseline labels, inserted {inserted_count} new vectors.")

        # Re-construct dataframe
        df_updated = pd.DataFrame(list(indexed_data.values()))

        # 3. Preprocess features and target
        y = df_updated["is_fraud"].astype(int)
        X = df_updated.drop(columns=["is_fraud", "transaction_id"])

        # Identify categorical columns and fill missing values
        categorical_features = []
        for col in X.columns:
            if pd.api.types.is_object_dtype(X[col]) or pd.api.types.is_string_dtype(X[col]):
                categorical_features.append(col)
                X[col] = X[col].fillna("UNKNOWN").astype(str)
            else:
                X[col] = X[col].fillna(-999)

        # 4. Train/Test split (Chronological/Sequential 80/20)
        split_idx = int(len(X) * 0.8)
        X_train = X.iloc[:split_idx].copy()
        X_test = X.iloc[split_idx:].copy()
        y_train = y.iloc[:split_idx].copy()
        y_test = y.iloc[split_idx:].copy()

        # For CatBoost compatibility, guarantee categorical columns are strings
        for col in categorical_features:
            X_train[col] = X_train[col].astype(str)
            X_test[col] = X_test[col].astype(str)

        # 5. Train Model
        logger.info("Fitting CatBoostClassifier...")
        model = CatBoostClassifier(
            iterations=150,  # Speed up retraining slightly for dynamic execution
            depth=6,
            learning_rate=0.1,
            loss_function="Logloss",
            eval_metric="AUC",
            random_seed=42,
            verbose=0,
        )

        model.fit(
            X_train,
            y_train,
            cat_features=categorical_features,
            eval_set=(X_test, y_test),
            use_best_model=True,
        )

        # 6. Evaluate metrics
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        accuracy = float(accuracy_score(y_test, y_pred))
        precision = float(precision_score(y_test, y_pred, zero_division=0))
        recall = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
        roc_auc = float(roc_auc_score(y_test, y_prob)) if len(set(y_test)) > 1 else 1.0

        # Save new version name
        timestamp_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        version_name = f"v_retrain_{timestamp_str}"
        model_filename = f"fraud_model_{version_name}.joblib"
        model_path = MODEL_DIR / model_filename

        # Dump joblib binary
        dump(model, model_path)
        logger.info(f"Trained model version '{version_name}' saved to {model_path}")

        # 7. Create DB version record
        model_ver = ModelVersion(
            version_id=str(uuid.uuid4()),
            version=version_name,
            model_path=str(model_path),
            dataset_size=len(df_updated),
            precision=round(precision, 4),
            recall=round(recall, 4),
            f1=round(f1, 4),
            roc_auc=round(roc_auc, 4),
            accuracy=round(accuracy, 4),
            is_active=False,  # Newly retrained model is NOT auto-activated until explicitly triggered
        )
        db.add(model_ver)
        db.commit()
        db.refresh(model_ver)

        # 8. Clean up disk using pruning policy
        version_manager.prune_old_versions(db)

        return {
            "status": "success",
            "version": version_name,
            "dataset_size": len(df_updated),
            "metrics": {
                "accuracy": round(accuracy, 4),
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1": round(f1, 4),
                "roc_auc": round(roc_auc, 4),
            }
        }


retraining_service = RetrainingService()
