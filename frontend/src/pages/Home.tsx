import { Link } from 'react-router-dom';
import { LANGS } from '../utils';
const F = [['Analyse instantanée', 'Un texte, une langue, un sentiment avec son score de confiance.'],
  ['Scores détaillés', 'La part de chaque classe, visible d’un coup d’œil.'],
  ['Suivi', 'Historique et statistiques enregistrés sur le serveur.']];
export default function Home() {
  return <>
    <section className="hero">
      <h1>Comprenez ce que vos textes ressentent</h1>
      <p>SentimentAI détecte le ton d’un texte grâce à un modèle de Machine Learning.</p>
      <Link className="primary" to="/analyze">Commencer une analyse</Link>
      <div className="langs">{Object.values(LANGS).map(l => <span key={l}>{l}</span>)}</div>
    </section>
    <section className="card">
      <h2>Comment ça marche</h2>
      <ol className="howto">
        <li><b>Choisissez la langue</b> de votre texte.</li>
        <li><b>Écrivez ou collez</b> une phrase, un avis ou un commentaire.</li>
        <li><b>Lancez l’analyse</b>, puis lisez le sentiment et son explication.</li>
      </ol>
    </section>
    <div className="grid three">{F.map(([t, d]) => <article className="card" key={t}><h3>{t}</h3><p className="muted">{d}</p></article>)}</div>
  </>;
}
