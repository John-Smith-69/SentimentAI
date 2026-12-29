
import os
import sqlite3
import pandas as pd

from evidently import Report
from evidently.presets import DataDriftPreset

# ==========================================
# CHEMINS DU PROJET
# ==========================================

PROJECT_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATASET_PATH = os.path.join(
    PROJECT_DIR,
    "dataset",
    "raw",
    "sentiments.csv"
)

DATABASE_PATH = os.path.join(
    PROJECT_DIR,
    "sentimentai.db"
)

REPORT_DIR = os.path.join(
    PROJECT_DIR,
    "monitoring",
    "reports"
)

REPORT_PATH = os.path.join(
    REPORT_DIR,
    "data_drift_report.html"
)

# ==========================================
# PREPARATION DES DONNEES
# ==========================================

def prepare_features(data):

    data = data.copy()

    data["text"] = data["text"].fillna("").astype(str)

    features = pd.DataFrame()

    features["language"] = data["language"].astype(str)

    features["text_length"] = data["text"].str.len()

    features["word_count"] = (
        data["text"].str.split().str.len()
    )

    return features


# ==========================================
# CHARGEMENT DES DONNEES DE REFERENCE
# ==========================================

def load_reference_data():

    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            "Dataset d'entrainement introuvable."
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = ["text", "language"]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(
                f"Colonne manquante dans le dataset : {column}"
            )

    return prepare_features(data)


# ==========================================
# CHARGEMENT DES DONNEES RECENTES
# ==========================================

def load_current_data():

    if not os.path.exists(DATABASE_PATH):
        raise FileNotFoundError(
            "Base de donnees SQLite introuvable."
        )

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        data = pd.read_sql_query(
            """
            SELECT text, language
            FROM analyses
            ORDER BY id DESC
            """,
            connection
        )
    finally:
        connection.close()

    if data.empty:
        raise ValueError(
            "Aucune analyse disponible pour le monitoring."
        )

    return prepare_features(data)


# ==========================================
# GENERATION DU RAPPORT
# ==========================================

def generate_report():

    print("\n===== SENTIMENTAI : DATA DRIFT MONITORING =====\n")

    reference_data = load_reference_data()

    current_data = load_current_data()

    print("Donnees de reference :", len(reference_data))
    print("Donnees recentes      :", len(current_data))

    if len(current_data) < 10:
        print(
            "\nATTENTION : moins de 10 analyses recentes."
        )
        print(
            "Le rapport sera genere, mais les resultats "
            "seront peu fiables statistiquement."
        )

    # Colonnes utilisees pour detecter les changements
    columns_to_monitor = [
        "language",
        "text_length",
        "word_count"
    ]

    # Configuration Evidently
    report = Report(
        metrics=[
            DataDriftPreset(
                columns=columns_to_monitor
            )
        ]
    )

    print("\nAnalyse des distributions en cours...")

    snapshot = report.run(
        reference_data=reference_data,
        current_data=current_data
    )

    # Creer le dossier de rapports si necessaire
    os.makedirs(
        REPORT_DIR,
        exist_ok=True
    )

    # Sauvegarder le rapport HTML
    snapshot.save_html(REPORT_PATH)

    print("\n===== RESULTAT =====")

    print("Rapport genere avec succes !")

    print("Fichier :", REPORT_PATH)

    print("\nOuvre ce fichier dans ton navigateur pour consulter")
    print("les resultats de la detection du Data Drift.")


# ==========================================
# EXECUTION
# ==========================================

if __name__ == "__main__":

    try:
        generate_report()

    except Exception as error:

        print("\nERREUR DE MONITORING :")
        print(error)
