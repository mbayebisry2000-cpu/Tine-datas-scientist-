import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(
    page_title="Diabetes Prediction",
    page_icon="🩺"
)

st.title("Prediction du diabete")
st.write("Veuillez renseigner les caracteristiques du patient.")

with st.form("prediction_form"):
    pregnancies = st.number_input(
        "Nombre de grossesses", min_value=0, value=2
    )
    glucose = st.number_input(
        "Glucose", min_value=1.0, value=120.0
    )
    blood_pressure = st.number_input(
        "Pression arterielle", min_value=1.0, value=70.0
    )
    skin_thickness = st.number_input(
        "Epaisseur de la peau", min_value=0.0, value=25.0
    )
    insulin = st.number_input(
        "Insuline", min_value=0.0, value=80.0
    )
    bmi = st.number_input(
        "IMC", min_value=0.1, value=28.5
    )
    pedigree = st.number_input(
        "Diabetes Pedigree Function",
        min_value=0.0,
        value=0.45
    )
    age = st.number_input(
        "Age", min_value=1, max_value=120, value=35
    )

    submitted = st.form_submit_button("Predire")

if submitted:
    data = {
        "Pregnancies": pregnancies,
        "Glucose": glucose,
        "BloodPressure": blood_pressure,
        "SkinThickness": skin_thickness,
        "Insulin": insulin,
        "BMI": bmi,
        "DiabetesPedigreeFunction": pedigree,
        "Age": age
    }

    try:
        response = requests.post(
            f"{API_URL}/predict",
            json=data,
            timeout=10
        )

        response.raise_for_status()
        prediction = response.json()["prediction"]

        if prediction == 1:
            st.warning("Prediction positive au diabete")
        else:
            st.success("Prediction negative au diabete")

    except requests.RequestException as error:
        st.error(f"Erreur de communication : {error}")

st.caption("Projet educatif - Ne constitue pas un diagnostic medical.")
