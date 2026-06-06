# app/ml/training/test_dataset_loader.py

from app.ml.training.dataset_loader import (
    load_ieee_dataset,
)


def test_loader():

    df = load_ieee_dataset()

    print("\n" + "=" * 80)
    print("IEEE DATASET LOADED")
    print("=" * 80)

    print("\nShape:")
    print(df.shape)

    print("\nColumns:")
    print(len(df.columns))

    print("\nFraud Distribution:")
    print(df["isFraud"].value_counts())

    print("\nFraud Percentage:")
    print(
        round(
            df["isFraud"].mean() * 100,
            2,
        ),
        "%",
    )

    print("\nSample:")
    print(df.head())


if __name__ == "__main__":
    test_loader()