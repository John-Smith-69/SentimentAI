
import os
import json
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd

from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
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

# ==================================================
# 1. CONFIGURATION
# ==================================================

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    PROJECT_DIR, "dataset", "raw", "sentiments.csv"
)

MODEL_DIR = os.path.join(PROJECT_DIR, "training")

# Le modèle actuel n'est pas remplacé.
MODEL_CANDIDATE_PATH = os.path.join(
    MODEL_DIR, "model_candidate.pkl"
)

METRICS_CANDIDATE_PATH = os.path.join(
    MODEL_DIR, "metrics_candidate.json"
)

os.makedirs(MODEL_DIR, exist_ok=True)

MLFLOW_DB = os.path.join(PROJECT_DIR, "mlflow.db")

mlflow.set_tracking_uri(
    "sqlite:///" + MLFLOW_DB.replace("\\", "/")
)

mlflow.set_experiment("SentimentAI")

LABELS = ["negatif", "neutre", "positif"]
LANGUAGES = ["fr", "en", "mg"]

# ==================================================
# 2. CHARGEMENT DU DATASET
# ==================================================

print("\n===== SENTIMENTAI : ENTRAINEMENT AMELIORE =====")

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

data = data.dropna(subset=required_columns).copy()

data["text"] = data["text"].astype(str).str.strip()
data["language"] = (
    data["language"].astype(str).str.lower().str.strip()
)
data["sentiment"] = (
    data["sentiment"].astype(str).str.lower().str.strip()
)

data = data[
    data["text"].ne("")
    & data["language"].isin(LANGUAGES)
    & data["sentiment"].isin(LABELS)
].copy()

data = data.drop_duplicates(
    subset=["text", "language"]
).reset_index(drop=True)

print("\nNombre de textes :", len(data))

print("\nRépartition des langues :")
print(data["language"].value_counts())

print("\nRépartition des sentiments :")
print(data["sentiment"].value_counts())

print("\nRépartition langue / sentiment :")
print(
    data.groupby(["language", "sentiment"])
    .size()
    .unstack(fill_value=0)
)

# ==================================================
# 3. VALIDATION DU DATASET
# ==================================================

if len(data) < 45:
    raise ValueError(
        "Dataset trop petit pour effectuer une evaluation fiable."
    )

if data["language"].nunique() != 3:
    raise ValueError(
        "Les trois langues fr, en et mg sont nécessaires."
    )

if data["sentiment"].nunique() != 3:
    raise ValueError(
        "Les trois sentiments sont nécessaires."
    )

group_counts = data.groupby(
    ["language", "sentiment"]
).size()

if len(group_counts) != 9 or group_counts.min() < 5:
    raise ValueError(
        "Chaque combinaison langue/sentiment doit contenir "
        "au moins 5 phrases."
    )

# ==================================================
# 4. PREPARATION DES DONNEES
# ==================================================

# On conserve exactement le format attendu par FastAPI.
X = (
    data["text"]
    + " [LANG_"
    + data["language"]
    + "]"
)

y = data["sentiment"]
languages = data["language"]

# Stratification simultanée par langue et sentiment.
stratification = (
    data["language"] + "_" + data["sentiment"]
)

(
    X_train,
    X_test,
    y_train,
    y_test,
    lang_train,
    lang_test
) = train_test_split(
    X,
    y,
    languages,
    test_size=0.25,
    random_state=42,
    stratify=stratification
)

print("\nTaille apprentissage :", len(X_train))
print("Taille test :", len(X_test))

print("\nRépartition du test par langue et sentiment :")
print(
    pd.DataFrame({
        "language": lang_test,
        "sentiment": y_test
    }).groupby(["language", "sentiment"]).size()
)

# ==================================================
# 5. CREATION DES CONFIGURATIONS
# ==================================================

def create_word_model():
    """Modèle utilisant les mots et groupes de mots."""

    return Pipeline([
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


def create_word_char_model():
    """Modèle combinant les mots et les caractères."""

    features = FeatureUnion([
        (
            "word",
            TfidfVectorizer(
                lowercase=True,
                analyzer="word",
                ngram_range=(1, 2),
                max_features=10000,
                sublinear_tf=True
            )
        ),
        (
            "char",
            TfidfVectorizer(
                lowercase=True,
                analyzer="char_wb",
                ngram_range=(3, 5),
                max_features=20000,
                sublinear_tf=True
            )
        )
    ])

    return Pipeline([
        ("features", features),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])


candidates = [
    {
        "name": "tfidf_word",
        "description": "TF-IDF mots et groupes de mots",
        "model": create_word_model()
    },
    {
        "name": "tfidf_word_char",
        "description": "TF-IDF mots et caractères",
        "model": create_word_char_model()
    }
]

# ==================================================
# 6. ENTRAINEMENT ET COMPARAISON
# ==================================================

results = []

for candidate in candidates:

    name = candidate["name"]
    model = candidate["model"]

    print("\n" + "=" * 55)
    print("ENTRAINEMENT :", candidate["description"])
    print("=" * 55)

    with mlflow.start_run(run_name=name):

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

        print(f"\nAccuracy  : {accuracy:.4f}")
        print(f"Precision : {precision:.4f}")
        print(f"Recall    : {recall:.4f}")
        print(f"F1 macro  : {f1:.4f}")

        print("\nRapport de classification :")
        print(
            classification_report(
                y_test,
                predictions,
                labels=LABELS,
                zero_division=0
            )
        )

        # Paramètres MLflow
        mlflow.log_params({
            "algorithm": "LogisticRegression",
            "vectorizer": name,
            "dataset_size": len(data),
            "training_size": len(X_train),
            "testing_size": len(X_test),
            "test_size": 0.25,
            "random_state": 42,
            "stratification": "language_and_sentiment"
        })

        # Métriques globales MLflow
        mlflow.log_metrics({
            "accuracy": accuracy,
            "precision_macro": precision,
            "recall_macro": recall,
            "f1_macro": f1
        })

        # Métriques détaillées par langue
        per_language = {}

        for language in LANGUAGES:

            mask = lang_test == language

            language_true = y_test[mask]
            language_pred = predictions[mask]

            lang_accuracy = accuracy_score(
                language_true,
                language_pred
            )

            lang_f1 = f1_score(
                language_true,
                language_pred,
                average="macro",
                labels=LABELS,
                zero_division=0
            )

            per_language[language] = {
                "accuracy": float(lang_accuracy),
                "f1_macro": float(lang_f1),
                "test_samples": int(mask.sum())
            }

            mlflow.log_metrics({
                f"{language}_accuracy": lang_accuracy,
                f"{language}_f1_macro": lang_f1
            })

            print(
                f"{language.upper()} | "
                f"Accuracy : {lang_accuracy:.4f} | "
                f"F1 : {lang_f1:.4f}"
            )

        # Rapport détaillé
        report = classification_report(
            y_test,
            predictions,
            labels=LABELS,
            output_dict=True,
            zero_division=0
        )

        # Matrice de confusion
        matrix = confusion_matrix(
            y_test,
            predictions,
            labels=LABELS
        )

        # Enregistrement du modèle dans MLflow
        mlflow.sklearn.log_model(
            model,
            artifact_path="sentiment_model"
        )

        results.append({
            "name": name,
            "description": candidate["description"],
            "model": model,
            "accuracy": float(accuracy),
            "precision_macro": float(precision),
            "recall_macro": float(recall),
            "f1_macro": float(f1),
            "per_language": per_language,
            "classification_report": report,
            "confusion_matrix": matrix.tolist()
        })

# ==================================================
# 7. SELECTION DU MEILLEUR CANDIDAT
# ==================================================

# Le F1 macro est prioritaire.
# L'accuracy départage les candidats en cas d'égalité.
best = max(
    results,
    key=lambda item: (
        item["f1_macro"],
        item["accuracy"]
    )
)

print("\n" + "=" * 55)
print("COMPARAISON DES MODELES")
print("=" * 55)

for result in results:
    print(
        f"{result['name']} | "
        f"Accuracy : {result['accuracy']:.4f} | "
        f"F1 macro : {result['f1_macro']:.4f}"
    )

print("\nMeilleur candidat :", best["name"])

# ==================================================
# 8. SAUVEGARDE DU MODELE CANDIDAT
# ==================================================

joblib.dump(
    best["model"],
    MODEL_CANDIDATE_PATH
)

metrics = {
    "date": datetime.now().isoformat(),
    "dataset_size": int(len(data)),
    "training_size": int(len(X_train)),
    "testing_size": int(len(X_test)),
    "split_strategy": "language_and_sentiment",
    "selected_model": best["name"],
    "accuracy": best["accuracy"],
    "precision_macro": best["precision_macro"],
    "recall_macro": best["recall_macro"],
    "f1_macro": best["f1_macro"],
    "per_language": best["per_language"],
    "classification_report": best["classification_report"],
    "confusion_matrix_labels": LABELS,
    "confusion_matrix": best["confusion_matrix"],
    "comparison": [
        {
            "name": result["name"],
            "accuracy": result["accuracy"],
            "precision_macro": result["precision_macro"],
            "recall_macro": result["recall_macro"],
            "f1_macro": result["f1_macro"],
            "per_language": result["per_language"]
        }
        for result in results
    ]
}

with open(
    METRICS_CANDIDATE_PATH,
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        metrics,
        file,
        ensure_ascii=False,
        indent=4
    )

# ==================================================
# 9. RESULTATS FINAUX
# ==================================================

print("\n" + "=" * 55)
print("RESULTATS FINAUX")
print("=" * 55)

print(f"Modèle sélectionné : {best['name']}")
print(f"Accuracy           : {best['accuracy']:.4f}")
print(f"Precision macro    : {best['precision_macro']:.4f}")
print(f"Recall macro       : {best['recall_macro']:.4f}")
print(f"F1 macro           : {best['f1_macro']:.4f}")

print("\nModèle candidat sauvegardé :")
print(MODEL_CANDIDATE_PATH)

print("\nMétriques sauvegardées :")
print(METRICS_CANDIDATE_PATH)

print("\nL'ancien model.pkl n'a pas été modifié.")
print("\nEntrainement et comparaison terminés !")
