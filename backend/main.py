
import os
import joblib

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import (
    initialize_database,
    save_analysis,
    get_analyses,
    delete_analysis,
    get_connection
)


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_PATH = os.path.join(
    PROJECT_DIR,
    "training",
    "model.pkl"
)

LANGUAGES = ("fr", "en", "mg")


# ==========================================
# CHARGEMENT DU MODELE
# ==========================================

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        "Modele introuvable. Lance training/train.py."
    )

model = joblib.load(MODEL_PATH)


# ==========================================
# APPLICATION FASTAPI
# ==========================================

app = FastAPI(
    title="SentimentAI API",
    description="API d'analyse de sentiments en français, anglais et malgache.",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# INITIALISATION DE LA BASE DE DONNEES
# ==========================================

@app.on_event("startup")
def startup_event():
    initialize_database()


# ==========================================
# FORMAT DES DONNEES
# ==========================================

class PredictionRequest(BaseModel):
    text: str = Field(min_length=2, max_length=5000)
    language: str


# ==========================================
# FONCTIONS UTILITAIRES
# ==========================================

def normalize_language(language: str) -> str:
    """Normalise le code de langue reçu par l'API."""
    return language.strip().lower()


def format_probabilities(probabilities):
    """Convertit les probabilités du modèle en pourcentages."""
    return {
        str(label): round(float(probability) * 100, 2)
        for label, probability in zip(
            model.classes_,
            probabilities
        )
    }


# ==========================================
# EXPLICATION MOT PAR MOT
# ==========================================

def expliquer(text, language):
    """Mesure la variation du score après suppression de chaque mot."""

    mots = text.split()[:100]

    if len(mots) < 2:
        return []

    phrases = (
        [mots]
        + [
            mots[:i] + mots[i + 1:]
            for i in range(len(mots))
        ]
    )

    variantes = [
        " ".join(phrase) + f" [LANG_{language}]"
        for phrase in phrases
    ]

    probas = model.predict_proba(variantes)
    classe = probas[0].argmax()

    return [
        {
            "word": mot,
            "impact": float(
                probas[0][classe] - probas[i + 1][classe]
            )
        }
        for i, mot in enumerate(mots)
    ]


# ==========================================
# ROUTES PRINCIPALES
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Bienvenue sur SentimentAI API",
        "status": "active",
        "version": "1.1.0"
    }


@app.get("/health")
def health():

    database_type = (
        "PostgreSQL"
        if os.getenv("DATABASE_URL")
        else "SQLite"
    )

    try:
        connection = get_connection()

        try:
            connection.execute("SELECT 1")
        finally:
            connection.close()

        return {
            "status": "healthy",
            "model_loaded": True,
            "database": database_type,
            "database_connected": True
        }

    except Exception as error:
        return {
            "status": "unhealthy",
            "model_loaded": True,
            "database": database_type,
            "database_connected": False,
            "error": str(error)
        }


# ==========================================
# EXPLICATION MOT PAR MOT
# ==========================================

def expliquer(text, language):
    """Retire chaque mot et mesure la variation du score de la classe predite."""
    mots = text.split()[:100]

    if len(mots) < 2:
        return []

    phrases = [mots] + [mots[:i] + mots[i + 1:] for i in range(len(mots))]
    variantes = [" ".join(p) + " [LANG_" + language + "]" for p in phrases]

    probas = model.predict_proba(variantes)
    classe = probas[0].argmax()

    return [
        {"word": mot, "impact": float(probas[0][classe] - probas[i + 1][classe])}
        for i, mot in enumerate(mots)
    ]


# ==========================================
# ANALYSE DE SENTIMENT
# ==========================================

@app.post("/predict")
def predict(request: PredictionRequest):

    text = request.text.strip()
    language = normalize_language(request.language)

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Le texte ne peut pas etre vide."
        )

    if language not in LANGUAGES:
        raise HTTPException(
            status_code=400,
            detail="Langue non prise en charge. Utilisez fr, en ou mg."
        )

    formatted_text = f"{text} [LANG_{language}]"

    try:
        prediction = model.predict([formatted_text])[0]

        probabilities = model.predict_proba(
            [formatted_text]
        )[0]

        confidence = round(
            float(max(probabilities)) * 100,
            2
        )

        # Explication de la prédiction mot par mot
        explanation = expliquer(text, language)

        # Enregistrement automatique de l'analyse
        analysis_id = save_analysis(
            text=text,
            language=language,
            sentiment=str(prediction),
            confidence=confidence
        )

        return {
            "id": analysis_id,
            "text": text,
            "language": language,
            "sentiment": str(prediction),
            "confidence": confidence,
            "explanation": explanation,
            "probabilities": format_probabilities(probabilities)
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la prediction : {str(error)}"
        )


# ==========================================
# HISTORIQUE DES ANALYSES
# ==========================================

@app.get("/history")
def history(limit: int = 100):

    if limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="La limite doit etre comprise entre 1 et 500."
        )

    analyses = get_analyses(limit)

    return {
        "total": len(analyses),
        "analyses": analyses
    }


# ==========================================
# SUPPRIMER UNE ANALYSE
# ==========================================

@app.delete("/history/{analysis_id}")
def remove_analysis(analysis_id: int):

    deleted = delete_analysis(analysis_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Analyse introuvable."
        )

    return {
        "message": "Analyse supprimee avec succes.",
        "id": analysis_id
    }
