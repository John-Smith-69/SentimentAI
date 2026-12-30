import type { Analysis } from '../types';
import { KEYS, SENT, pct } from '../utils';

export default function Explanation({ result }: { result: Analysis }) {
  const name = SENT[result.sentiment].label.toLowerCase();
  const [, second] = KEYS.filter(k => result.scores[k] !== undefined).sort((a, b) => result.scores[b]! - result.scores[a]!);
  const gap = second ? result.confidence - result.scores[second]! : 1;
  const words = result.explanation ?? [];
  const top = words.filter(w => w.impact > 0.005).sort((a, b) => b.impact - a.impact).slice(0, 3);
  const against = words.filter(w => w.impact < -0.005).sort((a, b) => a.impact - b.impact).slice(0, 3);
  const list = (l: typeof words) => l.map(w => `« ${w.word} »`).join(', ');

  return (
    <div className="why">
      <h3>Pourquoi « {name} » ?</h3>
      <p>Le modèle donne à cette classe la plus forte probabilité ({pct(result.confidence)})
        {second && <>, devant « {SENT[second].label.toLowerCase()} » ({pct(result.scores[second]!)})</>}.
        {' '}{gap < 0.15 ? 'L’écart est faible : le modèle hésite, vérifiez ce résultat.'
          : gap < 0.4 ? 'L’écart est moyen : la tendance existe sans être nette.' : 'L’écart est net.'}</p>
      {words.length === 0 ? <p className="muted">Le détail mot par mot n’est pas disponible pour cette analyse.</p> : <>
        <p className="words">{words.map((w, i) => {
          const strength = Math.min(Math.abs(w.impact) * 250, 70);
          const color = w.impact > 0 ? SENT[result.sentiment].color : 'var(--muted)';
          return <span key={i} className={w.impact < -0.005 ? 'against' : ''} style={{ animationDelay: `${Math.min(i, 30) * 50}ms`, background: `color-mix(in srgb, ${color} ${strength}%, transparent)` }}>{w.word}</span>;
        })}</p>
        <p>{top.length ? <>Les mots qui poussent le plus vers « {name} » : <b>{list(top)}</b>.</> : 'Aucun mot ne pèse nettement à lui seul.'}
          {against.length > 0 && <> Ceux qui vont dans l’autre sens (soulignés) : {list(against)}.</>}</p>
        <p className="muted">Chaque effet est mesuré en retirant le mot puis en recalculant le score. Il décrit le modèle, qui peut se tromper.</p>
      </>}
    </div>
  );
}
