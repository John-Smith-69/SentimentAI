
import pandas as pd
import os

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(
    PROJECT_DIR, "dataset", "raw", "sentiments.csv"
)

data = pd.read_csv(DATASET_PATH)

languages = ["fr", "en", "mg"]
sentiments = ["positif", "negatif", "neutre"]

print("\n===== CONTROLE DU DATASET SENTIMENTAI =====\n")

print("Nombre total de phrases :", len(data))

print("\nRépartition par langue et sentiment :")

distribution = pd.crosstab(
    data["language"],
    data["sentiment"]
)

print(distribution)

print("\n===== VERIFICATION =====")

for language in languages:
    for sentiment in sentiments:

        count = len(
            data[
                (data["language"] == language)
                & (data["sentiment"] == sentiment)
            ]
        )

        status = "OK" if count >= 50 else "A COMPLETER"

        print(
            f"{language.upper():5} | "
            f"{sentiment:8} | "
            f"{count:3} phrases | {status}"
        )

print("\nObjectif : 50 phrases par combinaison.")
