# Projet Tine-data-scientist

## 1. Краткое описание проекта (Description)

Projet de Machine Learning pour la prediction du diabete.
Il couvre la preparation des donnees, l'entrainement,
l'evaluation et le deploiement du modele.

## 2. Jeu de donnees

- 2000 observations.
- 8 caracteristiques.
- Variable cible : Outcome.

## 3. Modele

Pipeline de Machine Learning :

- SimpleImputer
- StandardScaler
- LogisticRegression

Modele sauvegarde dans :
`models/model.joblib/diabetes_model.joblib`

## 4. Technologies

Python, uv, Pandas, Scikit-learn, Hydra, DVC, MLflow,
Ruff, Pytest, FastAPI, Pydantic, Streamlit, Docker,
Docker Compose et GitHub.

## 5. Требования к окружению (Prerequis)

- Python 3.10
- uv
- Docker
- Docker Compose

Installation des dependances :

```bash
uv sync
```

## 6. Запуск проекта (Entrainement)

```bash
bash scripts/run.sh mon_modele data/raw/donnees.csv
```

Les resultats sont sauvegardes dans `results/experiments/`.

## 7. Architecture du TP3

```mermaid
flowchart LR
    A[Navigateur] --> B[Streamlit]
    B -->|HTTP JSON| C[FastAPI]
    C --> D[Pydantic]
    D --> E[Modele ML]
```

Deux services communiquent via le reseau Docker Compose :

- api : FastAPI, port 8000.
- frontend : Streamlit, port 8501.

## 8. Endpoints FastAPI

| Methode | Endpoint | Description |
|---------|----------|-------------|
| GET | / | Accueil |
| GET | /health | Etat du service |
| POST | /predict | Prediction |
| GET | /docs | Documentation Swagger |

## 9. Construction Docker

Le modele entraine doit etre disponible localement
avant la construction de l'image.

```bash
docker build -t diabetes-api .
```

## 10. Lancement avec Docker Compose

```bash
docker compose up --build -d
```

Verification des services :

```bash
docker compose ps
```

Consultation des journaux :

```bash
docker compose logs
```

Acces aux applications :

- FastAPI : http://localhost:8000/docs
- Streamlit : http://localhost:8501

Arret des services :

```bash
docker compose down
```

## 11. Variables d'environnement

- MODEL_PATH=/app/models/model.joblib/diabetes_model.joblib
- API_URL=http://api:8000

## 12. Validation et tests

```bash
uv run ruff check .
uv run pytest -v
```

Pydantic valide les donnees entrantes.
Les erreurs et les predictions sont journalisees.

## 13. Avertissement

Projet pedagogique.
Les predictions ne constituent pas un diagnostic medical.
