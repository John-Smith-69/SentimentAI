export default function About() {
  return <article className="card">
    <h2>Le projet</h2><p>SentimentAI analyse automatiquement le sentiment de textes en français, anglais et malagasy.</p>
    <h3>Objectifs</h3><p>Rendre l’analyse de sentiments accessible, avec des scores lisibles et un suivi des résultats.</p>
    <h3>Technologies</h3><p>React, TypeScript, Vite, Recharts. Backend FastAPI en Python. Modèle Scikit-learn (TF-IDF et régression logistique).</p>
  </article>;
}
