# SentimentAI, frontend

## Installation (Node.js 18+ ou 20+)
    npm install
    npm run dev        # http://localhost:5173
    npm run build      # version de production dans dist/

## Connexion au backend FastAPI
En développement, `/api` est relayé vers http://localhost:8000 (voir `vite.config.ts`) : aucune configuration CORS nécessaire.
Pour un autre serveur : copiez `.env.example` en `.env`, définissez `VITE_API_URL`, et autorisez l'origine du frontend avec `CORSMiddleware`.

## Contrat d'API attendu
`POST /api/analyze` avec `{"text": "...", "language": "fr|en|mg"}`
Réponse : `{"sentiment": "positive|negative|neutral", "confidence": 0.95, "scores": {...}}` (scores entre 0 et 1).

L'historique et les statistiques sont stockés dans le navigateur (localStorage). Aucun résultat n'est simulé.
