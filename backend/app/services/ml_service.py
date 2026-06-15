from app.ml.inference.predictor import predictor
from app.ml.training.preprocessing import preprocess_data


class MLService:

    def test_prediction(self):

        (
            X_train,
            X_test,
            y_train,
            y_test,
        ) = preprocess_data()

        sample = X_test.iloc[[0]]

        return predictor.predict(sample)

    def predict_transaction(self, db, transaction):
        """
        Extract features and predict fraud probability for a transaction.
        """
        from app.features.feature_pipeline import build_feature_vector
        features = build_feature_vector(db, transaction)
        return predictor.predict(features)


ml_service = MLService()