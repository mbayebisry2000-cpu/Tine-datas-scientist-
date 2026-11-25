
import logging
import os
from contextlib import asynccontextmanager
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

model = None
MODEL_PATH = os.getenv(
    "MODEL_PATH",
    "models/model.joblib/diabetes_model.joblib"
)

# Chargement du modele au demarr@asynccontextmanager
@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    logger.info("Demarrage de l'application")

    try:
        logger.info("Chemin du modele : %s", MODEL_PATH)
        model = joblib.load(MODEL_PATH)
        logger.info("Modele charge avec succes")
    except Exception:
        logger.exception("Erreur de chargement du modele")
        raise

    yield
    logger.info("Arret de l'application")
# Creation de l'application FastAPI
app = FastAPI(
    title="Diabetes Prediction API",
    description="API de prediction du diabete",
    version="1.0.0",
    lifespan=lifespan
)

# Journalisation des requetes
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(
        "Requete recue : %s %s",
        request.method,
        request.url.path
    )
    return await call_next(request)


# Gestion des erreurs de validation
@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc):
    logger.warning("Donnees d'entree invalides")
    return await request_validation_exception_handler(
        request, exc
    )


# Validation des donnees
class PatientData(BaseModel):
    Pregnancies: int = Field(ge=0)
    Glucose: float = Field(gt=0)
    BloodPressure: float = Field(gt=0)
    SkinThickness: float = Field(ge=0)
    Insulin: float = Field(ge=0)
    BMI: float = Field(gt=0)
    DiabetesPedigreeFunction: float = Field(ge=0)
    Age: int = Field(gt=0, le=120)


class PredictionResponse(BaseModel):
    prediction: Literal[0, 1]


@app.get("/")
def home():
    return {"message": "Bienvenue dans Diabetes Prediction API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict", response_model=PredictionResponse)
def predict(patient: PatientData):
    try:
        logger.info("Debut de la prediction")

        data = pd.DataFrame([patient.model_dump()])
        prediction = int(model.predict(data)[0])

        logger.info("Prediction terminee avec succes")

        return {"prediction": prediction}

    except Exception:
        logger.exception("Erreur pendant la prediction")

        raise HTTPException(
            status_code=500,
            detail="Erreur pendant la prediction"
        )
