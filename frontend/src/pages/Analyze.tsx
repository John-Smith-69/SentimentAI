import { useState } from 'react';
import { analyze } from '../services/api';
import type { Analysis, Language } from '../types';
import Explanation from '../components/Explanation';
import { KEYS, LANGS, SENT, pct } from '../utils';

const EXAMPLES: Record<Language, string[]> = {
  fr: ['Ce produit est vraiment excellent', 'Je suis très déçu du service'],
  en: ['I really love this phone', 'This is a terrible experience'],
  mg: ['Tsara be ity', 'Ratsy be ity'],
};

export default function Analyze({ onSaved }: { onSaved: () => void }) {
  const [text, setText] = useState('');
  const [language, setLanguage] = useState<Language>('fr');
  const [result, setResult] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState<{ ok: boolean; msg: string } | null>(null);
  const notify = (ok: boolean, msg: string) => { setToast({ ok, msg }); setTimeout(() => setToast(null), 5000); };

  async function run() {
    setLoading(true); setResult(null);
    try {
      const analysis = await analyze(text.trim(), language);
      setResult(analysis);

      await onSaved();

      notify(true, 'Analyse terminée.');
    } catch (e) {
      notify(false, (e as Error).message);
    }
    finally { setLoading(false); }
  }

  const step = result ? 4 : text.trim().length >= 2 ? 3 : 2;
  const ready = text.trim().length >= 2 && !loading;

  return (
    <div className="grid two">
      <ol className="steps wide">
        {['Choisissez la langue', 'Écrivez votre texte', 'Cliquez sur Analyser', 'Lisez l’explication'].map((t, i) =>
          <li key={t} className={i + 1 < step ? 'done' : i + 1 === step ? 'now' : ''}>{t}</li>)}
      </ol>
      <section className="card">
        <div className="tabs" role="group" aria-label="Langue">
          {(Object.keys(LANGS) as Language[]).map(l =>
            <button key={l} aria-pressed={l === language} onClick={() => setLanguage(l)}>{LANGS[l]}</button>)}
        </div>
        <div className="examples"><span className="muted">Essayez un exemple :</span>
          {EXAMPLES[language].map(x => <button key={x} className="ghost" onClick={() => { setText(x); setResult(null); }}>{x}</button>)}
        </div>
        <textarea rows={9} onKeyDown={e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey) && ready) run(); }} maxLength={5000} value={text} onChange={e => { setText(e.target.value); setResult(null); }} placeholder="Saisissez ou collez un texte" aria-label="Texte à analyser" />
        <div className="row"><span className="muted">{text.length} / 5000</span>
          <button className="primary" onClick={run} disabled={loading || text.trim().length < 2}>{loading ? <><i className="spin" /> Analyse…</> : 'Analyser'}</button>
        </div>
        <p className="muted">{text.trim().length < 2 ? 'Écrivez au moins 2 caractères pour activer le bouton.' : 'Astuce : Ctrl + Entrée lance aussi l’analyse.'}</p>
      </section>
      <section className="card" aria-live="polite">
        {!result ? (loading
          ? <div className="waiting"><div className="dots"><i /><i /><i /></div><p className="muted">Le modèle analyse votre texte…</p></div>
          : <p className="muted">Le résultat et son explication apparaîtront ici.</p>) : <div className="reveal">
          <h2 style={{ color: SENT[result.sentiment].color }}>{SENT[result.sentiment].icon} {SENT[result.sentiment].label}</h2>
          <p>Confiance : <b>{pct(result.confidence)}</b></p>
          <div className="spectrum">{KEYS.map(k => <div key={k} style={{ flexGrow: result.scores[k] ?? 0, background: SENT[k].color }} />)}</div>
          {KEYS.filter(k => result.scores[k] !== undefined).map(k =>
            <div className="row" key={k}><span>{SENT[k].label}</span><b>{pct(result.scores[k]!)}</b></div>)}
          <Explanation result={result} />
        </div>}
      </section>
      {toast && <div role="status" className={`toast ${toast.ok ? 'ok' : 'ko'}`}>{toast.msg}</div>}
    </div>
  );
}
