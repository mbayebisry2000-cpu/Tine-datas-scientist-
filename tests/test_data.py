from pathlib import Path

import pandas as pd


def test_dataset_loading():
    data_path = Path("data/raw/donnees.csv")
    assert data_path.exists()
    data = pd.read_csv(data_path)
    assert not data.empty
    assert "Outcome" in data.columns
