
import os
import json
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd

from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    PROJECT_DIR, "dataset", "raw", "sentiments.csv"
)

MODEL_DIR = os.path.join(PROJECT_DIR, "training")
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
METRICS_PATH = os.path.join(MODEL_DIR, "metrics.json")

os.makedirs(MODEL_DIR, exist_ok=True)

# MLflow : stockage des expériences dans SQLite
MLFLOW_DB = os.path.join(PROJECT_DIR, "mlflow.db")

mlflow.set_tracking_uri(
    "sqlite:///" + MLFLOW_DB.replace("\\", "/")
)

mlflow.set_experiment("SentimentAI")

# --------------------------------------------------
# 2. CHARGEMENT DU DATASET
# --------------------------------------------------

print("\n===== SENTIMENTAI : ENTRAINEMENT =====")

if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(
        f"Dataset introuvable : {DATASET_PATH}"
    )

data = pd.read_csv(DATASET_PATH)

required_columns = ["text", "language", "sentiment"]

if not all(column in data.columns for column in required_columns):
    raise ValueError(
        "Le dataset doit contenir les colonnes : "
        "text, language, sentiment"
    )

data = data.dropna(subset=required_columns)

data["text"] = data["text"].astype(str).str.strip()
data["language"] = data["language"].astype(str).str.lower().str.strip()
data["sentiment"] = data["sentiment"].astype(str).str.lower().str.strip()

data = data[
    data["text"].ne("")
    & data["language"].isin(["fr", "en", "mg"])
    & data["sentiment"].isin(["positif", "negatif", "neutre"])
]

data = data.drop_duplicates(subset=["text", "language"])

print("\nNombre de textes :", len(data))
print("\nRépartition des langues :")
print(data["language"].value_counts())

print("\nRépartition des sentiments :")
print(data["sentiment"].value_counts())

# --------------------------------------------------
# 3. VERIFICATION DU DATASET
# --------------------------------------------------

if len(data) < 18:
    raise ValueError(
        "Dataset trop petit : ajoute davantage de phrases."
    )

if data["sentiment"].nunique() < 3:
    raise ValueError(
        "Les trois catégories de sentiments sont nécessaires."
    )

if data["language"].nunique() < 3:
    raise ValueError(
        "Les trois langues (fr, en, mg) sont nécessaires."
    )

# Chaque combinaison langue/sentiment doit avoir
# au moins deux exemples pour permettre le découpage.
counts = data.groupby(["language", "sentiment"]).size()

if counts.min() < 2:
    raise ValueError(
        "Chaque combinaison langue/sentiment doit contenir "
        "au moins deux exemples."
    )

# --------------------------------------------------
# 4. PREPARATION DES DONNEES
# --------------------------------------------------

X = data["text"] + " [LANG_" + data["language"] + "]"
y = data["sentiment"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# --------------------------------------------------
# 5. CREATION DU MODELE
# --------------------------------------------------

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42
        )
    )
])

# --------------------------------------------------
# 6. ENTRAINEMENT ET SUIVI MLFLOW
# --------------------------------------------------

with mlflow.start_run(run_name="sentimentai_training"):

    print("\nEntrainement du modele en cours...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    precision = precision_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    # Enregistrement des paramètres
    mlflow.log_params({
        "algorithm": "LogisticRegression",
        "vectorizer": "TF-IDF",
        "ngram_range": "(1, 2)",
        "max_features": 10000,
        "max_iter": 2000,
        "dataset_size": len(data),
        "training_size": len(X_train),
        "testing_size": len(X_test)
    })

    # Enregistrement des métriques
    mlflow.log_metrics({
        "accuracy": accuracy,
        "precision_macro": precision,
        "recall_macro": recall,
        "f1_macro": f1
    })

    # Sauvegarde du modèle
    joblib.dump(model, MODEL_PATH)

    mlflow.sklearn.log_model(
        model,
        artifact_path="sentiment_model"
    )

    # Rapport d'évaluation
    report = classification_report(
        y_test,
        predictions,
        output_dict=True,
        zero_division=0
    )

    metrics = {
        "date": datetime.now().isoformat(),
        "dataset_size": len(data),
        "accuracy": accuracy,
        "precision_macro": precision,
        "recall_macro": recall,
        "f1_macro": f1,
        "classification_report": report,
        "confusion_matrix": confusion_matrix(
            y_test,
            predictions,
            labels=["negatif", "neutre", "positif"]
        ).tolist()
    }

    with open(METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, ensure_ascii=False, indent=4)

# --------------------------------------------------
# 7. RESULTATS
# --------------------------------------------------

print("\n===== RESULTATS =====")

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1-score  : {f1:.4f}")

print("\nRapport de classification :")
print(
    classification_report(
        y_test,
        predictions,
        zero_division=0
    )
)

print("\nModele sauvegarde :", MODEL_PATH)
print("Metriques sauvegardees :", METRICS_PATH)

print("\nEntrainement termine !")
