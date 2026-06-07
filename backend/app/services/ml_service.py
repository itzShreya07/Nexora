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


ml_service = MLService()