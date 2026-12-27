
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from agents.prediction_agent import FEATURES

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "city_day.csv"
MODEL_DIR = ROOT / "models"
MODEL_PATH = MODEL_DIR / "model.pkl"

LABELS = [
    "Good",
    "Satisfactory",
    "Moderate",
    "Poor",
    "Very Poor",
    "Severe",
]


def load_dataset():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Real dataset not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required = FEATURES + ["AQI_Bucket"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {missing}"
        )

    return df


def train_or_load_model():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # Retrain from the real dataset instead of loading the old model.
    df = load_dataset()

    # Keep rows with known AQI categories.
    df = df.dropna(subset=["AQI_Bucket"]).copy()

    # Ensure only the six expected categories are used.
    df = df[df["AQI_Bucket"].isin(LABELS)].copy()

    X = df[FEATURES].apply(
        pd.to_numeric, errors="coerce"
    )
    y = df["AQI_Bucket"].astype(str)

    # Split before fitting the imputer to avoid data leakage.
    from sklearn.model_selection import train_test_split

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=150,
                random_state=42,
                class_weight="balanced",
                n_jobs=-1,
            ),
        ),
    ])

    model.fit(X_train, y_train)

    # Report a held-out test score for basic evaluation.
    accuracy = model.score(X_test, y_test)
    print(f"Real dataset test accuracy: {accuracy:.2%}")
    print(f"Training rows: {len(X_train):,}")
    print(f"Test rows: {len(X_test):,}")
    print("Classes:", list(model.classes_))

    # Save the new, compatible model.
    joblib.dump(model, MODEL_PATH)

    return model
