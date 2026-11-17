import argparse
import logging
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
import yaml
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    try:
        # Lecture de la configuration
        with open("configs/config.yaml", encoding="utf-8") as file:
            config = yaml.safe_load(file)

        model_config = config["model"]
        experiment_config = config["experiment"]

        # Chargement des données
        logger.info("Chargement des données : %s", args.data)
        data = pd.read_csv(args.data)

        target = config["data"]["target"]
        X = data.drop(columns=[target]).copy()
        y = data[target]

        # Nettoyage des valeurs impossibles
        columns_to_clean = [
            "Glucose",
            "BloodPressure",
            "SkinThickness",
            "Insulin",
            "BMI",
        ]
        X[columns_to_clean] = X[columns_to_clean].replace(0, float("nan"))
        logger.warning("Les zéros impossibles ont été remplacés par des valeurs manquantes")

        # Séparation des données
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=model_config["test_size"],
            random_state=args.seed,
            stratify=y,
        )

        # Création du modèle
        if args.model != "LogisticRegression":
            raise ValueError("Seul LogisticRegression est configuré.")

        model = Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                C=model_config["C"],
                max_iter=model_config["max_iter"],
                random_state=args.seed,
            )),
        ])

        # Entraînement
        logger.info("Début de l'entraînement")
        model.fit(X_train, y_train)

        # Évaluation
        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]

        metrics = {
            "accuracy": accuracy_score(y_test, predictions),
            "precision": precision_score(y_test, predictions, zero_division=0),
            "recall": recall_score(y_test, predictions, zero_division=0),
            "f1_score": f1_score(y_test, predictions, zero_division=0),
            "roc_auc": roc_auc_score(y_test, probabilities),
        }

        # Suivi avec MLflow
        mlflow.set_tracking_uri(experiment_config["tracking_uri"])
        mlflow.set_experiment(experiment_config["name"])

        with mlflow.start_run(run_name=f"{args.model}_seed{args.seed}"):
            mlflow.log_params({
                "model": args.model,
                "random_seed": args.seed,
                "test_size": model_config["test_size"],
                "C": model_config["C"],
                "max_iter": model_config["max_iter"],
            })
            mlflow.log_metrics(metrics)
            mlflow.sklearn.log_model(
                model,
                name="diabetes_model",
                skops_trusted_types=["numpy.dtype"],
            )
        # Sauvegarde du modèle
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, output_dir / "diabetes_model.joblib")

        logger.info("Résultats : %s", metrics)
        logger.info("Modèle sauvegardé dans %s", output_dir)
        logger.info("Entraînement terminé avec succès")

    except Exception:
        logger.exception("Une erreur est survenue pendant l'entraînement")
        raise


if __name__ == "__main__":
    main()
