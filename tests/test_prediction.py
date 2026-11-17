import joblib
import pandas as pd
from pathlib import Path

def test_prediction_output():
    model_path = Path("results/experiments/LogisticRegression_seed42/diabetes_model.joblib")
    data = pd.read_csv("data/raw/donnees.csv")
    model = joblib.load(model_path)
    features = data.drop(columns=["Outcome"]).head(5)
    predictions = model.predict(features)
    assert len(predictions) == 5
    assert set(predictions).issubset({0, 1})
