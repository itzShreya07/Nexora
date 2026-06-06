from pathlib import Path

import shap
from joblib import load

from app.ml.training.preprocessing import (
    preprocess_data,
)


MODEL_PATH = Path(
    "app/ml/model_registry/fraud_model_v1.joblib"
)


def explain_prediction():

    model = load(MODEL_PATH)

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = preprocess_data()

    sample = X_test.iloc[:1]

    explainer = shap.TreeExplainer(
        model
    )

    shap_values = explainer.shap_values(
        sample
    )

    feature_importance = sorted(
        zip(
            sample.columns,
            shap_values[0],
        ),
        key=lambda x: abs(x[1]),
        reverse=True,
    )

    print("\nTop Contributing Features:")

    for feature, value in feature_importance[:10]:

        print(
            f"{feature}: {value:.4f}"
        )