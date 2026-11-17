import argparse
import logging
from pathlib import Path

import joblib
import pandas as pd

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Faire une prédiction de diabète")
    parser.add_argument("--model", required=True, help="Chemin du modèle entraîné")
    parser.add_argument("--data", required=True, help="Fichier CSV à prédire")
    args = parser.parse_args()

    model_path = Path(args.model)
    data_path = Path(args.data)

    try:
        model = joblib.load(model_path)
        data = pd.read_csv(data_path)
        predictions = model.predict(data)
        print(predictions)
        logger.info("Prédictions réalisées avec succès.")
    except Exception:
        logger.exception("Erreur pendant la prédiction.")
        raise


if __name__ == "__main__":
    main()
