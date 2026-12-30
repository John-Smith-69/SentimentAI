SentimentAI — Analyse intelligente de sentiments multilingue

<p align="center">   <strong>Une application d'intelligence artificielle pour analyser automatiquement les sentiments exprimés dans des textes en français, anglais et malgache.</strong> </p>

<p align="center">   <img src="https://img.shields.io/badge/Python-3.12%2B-blue" />   <img src="https://img.shields.io/badge/React-Vite-61DAFB" />   <img src="https://img.shields.io/badge/FastAPI-API-009688" />   <img src="https://img.shields.io/badge/Scikit--learn-Machine%20Learning-orange" />   <img src="https://img.shields.io/badge/MLflow-Experiment%20Tracking-blueviolet" />   <img src="https://img.shields.io/badge/Docker-Containerization-2496ED" /> </p>

1. Présentation du projet

SentimentAI est une application web basée sur l'intelligence artificielle et le Machine Learning. Elle permet d'analyser automatiquement le sentiment d'un texte et de déterminer s'il est positif, négatif ou neutre.

L'application prend en charge trois langues :

🇫🇷 Français (FR)

🇬🇧 Anglais (EN)

🇲🇬 Malagasy (MG)

Le projet utilise un modèle de classification entraîné avec Scikit-learn, une API REST développée avec FastAPI et une interface utilisateur développée avec React.

2. Objectifs

Les principaux objectifs de SentimentAI sont :

Automatiser l'analyse des sentiments.

Reconnaître les sentiments positifs, négatifs et neutres.

Prendre en charge trois langues.

Fournir un score de confiance pour chaque prédiction.

Enregistrer et consulter l'historique des analyses.

Mettre en place un pipeline Machine Learning reproductible.

Surveiller l'évolution des données grâce au Data Drift Monitoring.

3. Application en ligne

Application web :

https://huggingface.co/spaces/Nandrianina20/SentimentAI

Repository GitHub :

https://github.com/John-Smith-69/SentimentAI

Documentation de l'API :

https://sentimentai-api-ckpp.onrender.com/docs

4. Fonctionnalités

Fonctionnalité

Description

Analyse de sentiments

Classification positive, négative ou neutre

Multilingue

Français, anglais et malgache

Score de confiance

Affichage de la confiance de prédiction

Historique

Conservation des analyses précédentes

Statistiques

Visualisation des résultats

API REST

Communication entre frontend et modèle IA

Monitoring

Détection des changements de distribution des données

5. Architecture technique

Le projet est organisé autour de six composants principaux :

Dataset : collecte et préparation des données.

Machine Learning : entraînement et évaluation du modèle.

Backend : exposition des fonctionnalités via FastAPI.

Frontend : interface utilisateur React.

Persistance : stockage des analyses avec PostgreSQL.

MLOps : suivi des expériences, automatisation et monitoring.

Pipeline Machine Learning

flowchart LR
    A["Dataset CSV<br/>450 phrases"] --> B["Prétraitement"]
    B --> C["Train / Test"]
    C --> D["TF-IDF<br/>Word + Character"]
    D --> E["Logistic Regression"]
    E --> F["Évaluation"]
    E --> G["MLflow"]
    F --> H["Modèle final<br/>model.pkl"]

Architecture de déploiement

flowchart TB
    A["Utilisateur"] --> B["Frontend React<br/>Hugging Face Spaces"]
    B <-->|"HTTPS / JSON"| C["FastAPI<br/>Render"]
    C --> D["Modèle Scikit-learn"]
    C <--> E[("PostgreSQL<br/>Render")]
    F["GitHub Actions"] --> G["Evidently"]
    E --> G
    G --> H["Rapport Data Drift"]

Déploiement actuel :

Frontend React : Hugging Face Spaces (Static).

Backend FastAPI : Render.

Base de données : PostgreSQL sur Render.

6. Technologies utilisées

Domaine

Technologies

Langage principal

Python

Machine Learning

Scikit-learn

Traitement des données

Pandas, NumPy

Vectorisation

TF-IDF

Classification

Logistic Regression

Suivi des expériences

MLflow

Backend

FastAPI, Uvicorn

Frontend

React, TypeScript, Vite

Base de données

PostgreSQL

Monitoring

Evidently

Conteneurisation

Docker

Automatisation

GitHub Actions

Hébergement frontend

Hugging Face Spaces

Hébergement backend

Render

Versionnement

Git et GitHub

7. Structure du projet

SentimentAI/
│
├── backend/
│   ├── main.py
│   └── database.py
│
├── dataset/
│   ├── raw/
│   │   └── sentiments.csv
│   └── processed/
│
├── training/
│   ├── train.py
│   ├── check_dataset.py
│   ├── add_dataset.py
│   ├── model.pkl
│   └── metrics.json
│
├── monitoring/
│   ├── data_drift.py
│   └── reports/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── scripts/
│   └── import_history.py
│
├── tests/
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── data-drift.yml
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── requirements.txt
└── README.md

8. Dataset

Le dataset utilisé pour entraîner le modèle est sentiments.csv.

Il contient 450 phrases, réparties de manière équilibrée :

Langue

Positif

Négatif

Neutre

Total

Français

50

50

50

150

Anglais

50

50

50

150

Malagasy

50

50

50

150

Total

150

150

150

450

Les trois classes de classification sont :

positif

negatif

neutre

9. Entraînement du modèle

Le modèle utilise une approche de Machine Learning supervisé.

Étapes d'entraînement

Chargement du dataset.

Nettoyage et préparation des textes.

Ajout d'un marqueur de langue.

Séparation des données en ensembles d'entraînement et de test.

Vectorisation TF-IDF avec des caractéristiques de mots et de caractères.

Classification avec Logistic Regression.

Évaluation et comparaison des modèles.

Sauvegarde du modèle final.

Résultats obtenus

Sur la dernière évaluation réalisée :

Métrique

Résultat

Accuracy

99,12 %

Precision macro

99,15 %

Recall macro

99,12 %

F1-score macro

99,12 %

Ces résultats proviennent d'une séparation train/test sur le dataset actuel. Les données sont en partie synthétiques et construites à partir de formulations répétitives : ces scores ne garantissent donc pas une précision équivalente sur des textes réels inconnus. Des données plus diversifiées et une validation par des locuteurs natifs, notamment en malgache, restent nécessaires.

Exécuter l'entraînement

python training/train.py

Vérifier le dataset

python training/check_dataset.py

Le modèle final est sauvegardé dans :

training/model.pkl

Les métriques sont sauvegardées dans :

training/metrics.json

10. Installation et exécution locale

Prérequis

Python 3.12 recommandé

Node.js et npm

Git

Un éditeur de code (Visual Studio Code recommandé)

1. Cloner le repository

git clone https://github.com/John-Smith-69/SentimentAI.git
cd SentimentAI

2. Créer un environnement virtuel Python

python -m venv .venv
.venv\Scripts\Activate.ps1

3. Installer les dépendances

python -m pip install --upgrade pip
pip install -r requirements.txt

4. Lancer le backend

Depuis la racine du projet :

uvicorn backend.main:app --reload

L'API sera accessible à :

http://127.0.0.1:8000

Documentation interactive :

http://127.0.0.1:8000/docs

5. Lancer le frontend

Dans un deuxième terminal :

cd frontend
npm install
npm run dev

Le frontend utilise l'adresse de l'API configurée dans son fichier .env (VITE_API_URL). Pour un environnement local, configure cette variable avec l'adresse du backend local.

11. API REST

L'API FastAPI fournit les principaux endpoints suivants :

Méthode

Endpoint

Description

GET

/

Vérification de l'API

GET

/health

État du service et de la base de données

POST

/predict

Analyse d'un texte

GET

/history

Consultation de l'historique

DELETE

/history/{analysis_id}

Suppression d'une analyse

Exemple de prédiction

Requête :

{
  "text": "Je suis très satisfait de ce produit.",
  "language": "fr"
}

L'API retourne notamment :

Le sentiment prédit.

Le score de confiance.

Les probabilités des différentes classes.

La documentation Swagger permet de tester les endpoints directement :

https://sentimentai-api-ckpp.onrender.com/docs

12. MLOps et monitoring

MLflow

MLflow est utilisé pour :

Suivre les expériences d'entraînement.

Enregistrer les paramètres.

Enregistrer les métriques.

Conserver les artefacts des modèles.

GitHub Actions

Les workflows automatisent :

Les vérifications du projet.

Les tests du pipeline CI.

L'exécution périodique du monitoring.

Evidently

Evidently permet de surveiller le Data Drift en comparant les données de référence avec les analyses récentes.

Les rapports HTML sont générés et archivés comme artefacts des workflows GitHub Actions.

Docker

Docker permet de construire une image de l'API et d'exécuter le backend dans un environnement conteneurisé.

Pour lancer le projet avec Docker Compose :

docker compose up --build

13. Limites et perspectives d'amélioration

Les améliorations futures envisagées sont :

Augmenter la taille et la diversité du dataset.

Collecter davantage de phrases réelles.

Faire valider les exemples malgaches par des locuteurs natifs.

Améliorer la généralisation du modèle.

Comparer plusieurs algorithmes de classification.

Ajouter des mécanismes de réentraînement.

Améliorer le suivi des performances en production.

14. Auteur et projet

Projet : SentimentAI
Domaine : Intelligence artificielle et Machine Learning
Type : Application web multilingue
Langues prises en charge : Français, Anglais et Malagasy

Repository GitHub : https://github.com/John-Smith-69/SentimentAI

Application en ligne : https://huggingface.co/spaces/Nandrianina20/SentimentAI

<p align="center">
  <strong>SentimentAI — Comprendre les émotions à travers le texte.</strong>
</p>