# app/ml/training/dataset_loader.py

from pathlib import Path

import pandas as pd


DATASET_DIR = Path("datasets/IEEE_CIS")


def load_ieee_dataset() -> pd.DataFrame:
    """
    Load and merge IEEE-CIS transaction and identity datasets.
    """

    transaction_path = (
        DATASET_DIR / "train_transaction.csv"
    )

    identity_path = (
        DATASET_DIR / "train_identity.csv"
    )

    transaction_df = pd.read_csv(
        transaction_path
    )

    identity_df = pd.read_csv(
        identity_path
    )

    merged_df = transaction_df.merge(
        identity_df,
        on="TransactionID",
        how="left",
    )

    return merged_df


def load_nexora_dataset() -> pd.DataFrame:
    """
    Load the native Nexora fraud dataset.
    """
    path = Path("datasets/nexora_dataset.csv")
    return pd.read_csv(path)