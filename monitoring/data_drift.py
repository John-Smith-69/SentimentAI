
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import psycopg
from evidently import Report
from evidently.presets import DataDriftPreset
from psycopg.rows import dict_row


# ==========================================
# CHEMINS DU PROJET
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_PATH = PROJECT_DIR / "dataset" / "raw" / "sentiments.csv"

REPORT_DIR = PROJECT_DIR / "monitoring" / "reports"

TIMESTAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

REPORT_PATH = REPORT_DIR / f"data_drift_report_{TIMESTAMP}.html"


# ==========================================
# PREPARATION DES DONNEES
# ==========================================

def prepare_features(data):
    data = data.copy()

    data["text"] = data["text"].fillna("").astype(str)
    data["language"] = data["language"].fillna("unknown").astype(str)

    features = pd.DataFrame()

    features["language"] = data["language"]
    features["text_length"] = data["text"].str.len()
    features["word_count"] = data["text"].str.split().str.len()

    return features


# ==========================================
# DONNEES DE REFERENCE
# ==========================================

def load_reference_data():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset introuvable : {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = ["text", "language"]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(
                f"Colonne manquante dans le dataset : {column}"
            )

    if data.empty:
        raise ValueError("Le dataset de reference est vide.")

    return prepare_features(data)


# ==========================================
# DONNEES RECENTES - POSTGRESQL
# ==========================================

def load_current_data():

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL absent. Verifie le secret GitHub Actions."
        )

    print("Connexion a PostgreSQL...")

    with psycopg.connect(
        database_url,
        connect_timeout=30,
        row_factory=dict_row
    ) as connection:

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT text, language
                FROM analyses
                ORDER BY id DESC
                LIMIT 500
            """)

            rows = cursor.fetchall()

    data = pd.DataFrame(rows)

    if data.empty:
        raise ValueError(
            "Aucune analyse trouvee dans PostgreSQL."
        )

    print("Connexion PostgreSQL reussie.")

    return prepare_features(data)


# ==========================================
# GENERATION DU RAPPORT
# ==========================================

def generate_report():

    print("\n===== SENTIMENTAI : DATA DRIFT MONITORING =====\n")

    print("Source de donnees : PostgreSQL")

    reference_data = load_reference_data()
    current_data = load_current_data()

    print("\nDonnees de reference :", len(reference_data))
    print("Donnees recentes      :", len(current_data))

    if len(current_data) < 10:
        print("\nATTENTION : moins de 10 analyses recentes.")
        print("Les resultats seront peu fiables statistiquement.")

    columns_to_monitor = [
        "language",
        "text_length",
        "word_count"
    ]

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

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    snapshot.save_html(str(REPORT_PATH))

    if not REPORT_PATH.exists():
        raise RuntimeError("Le rapport HTML n'a pas ete genere.")

    print("\n===== RESULTAT =====")
    print("Monitoring termine avec succes !")
    print("Rapport genere :", REPORT_PATH)
    print("Taille du rapport :", REPORT_PATH.stat().st_size, "octets")


# ==========================================
# EXECUTION
# ==========================================

if __name__ == "__main__":

    try:
        generate_report()

    except Exception as error:
        print("\nERREUR DE MONITORING :")
        print(error)
        raise SystemExit(1)
