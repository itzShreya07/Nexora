from pathlib import Path

import shap
import pandas as pd
from joblib import load


from app.ml.model_registry import model_registry

def get_explainer_and_model():
    model = model_registry.get_active_model()
    if model is None:
        return None, None
    # Lazily construct/return TreeExplainer
    return shap.TreeExplainer(model), model


FEATURE_LABELS = {
    "amount": "High transaction amount",
    "transaction_count_24h": "High transaction velocity",
    "transaction_count_1h": "Recent transaction spike",
    "transaction_count_5m": "Rapid transaction burst",
    "device_switch_count": "Multiple devices recently used",
    "is_international": "International transaction",
    "merchant_risk_score": "High-risk merchant",
    "unique_cities_last_30d": "Unusual location activity",
    "unique_merchants_last_30d": "Unusual merchant activity",
    "days_since_last_transaction": "Behavior pattern deviation",
}


def explain_features(
    features: dict,
    top_n: int = 5,
):

    explainer, model = get_explainer_and_model()
    if explainer is None or model is None:
        return {"top_factors": []}

    features_df = pd.DataFrame([features])

    if (
        hasattr(model, "feature_names_")
        and model.feature_names_ is not None
    ):
        features_df = features_df[
            model.feature_names_
        ]

    shap_values = explainer.shap_values(
        features_df
    )

    contributions = []

    for feature, impact in zip(
        features_df.columns,
        shap_values[0],
    ):
        contributions.append(
            {
                "feature": feature,
                "label": FEATURE_LABELS.get(
                    feature,
                    feature,
                ),
                "impact": round(
                    float(impact),
                    4,
                ),
            }
        )

    contributions.sort(
        key=lambda x: abs(x["impact"]),
        reverse=True,
    )

    return {
        "top_factors": contributions[:top_n]
    }