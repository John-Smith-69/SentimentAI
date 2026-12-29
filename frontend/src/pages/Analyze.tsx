import { useState } from 'react';
import { analyze } from '../services/api';
import type { Analysis, Language } from '../types';
import { KEYS, LANGS, SENT, pct } from '../utils';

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

  return (
    <div className="grid two">
      <section className="card">
        <div className="tabs" role="group" aria-label="Langue">
          {(Object.keys(LANGS) as Language[]).map(l =>
            <button key={l} aria-pressed={l === language} onClick={() => setLanguage(l)}>{LANGS[l]}</button>)}
        </div>
        <textarea rows={9} maxLength={5000} value={text} onChange={e => setText(e.target.value)} placeholder="Saisissez ou collez un texte" aria-label="Texte à analyser" />
        <div className="row"><span className="muted">{text.length} / 5000</span>
          <button className="primary" onClick={run} disabled={loading || text.trim().length < 2}>{loading ? <><i className="spin" /> Analyse…</> : 'Analyser'}</button>
        </div>
      </section>
      <section className="card" aria-live="polite">
        {!result ? <p className="muted">{loading ? 'Le modèle analyse votre texte…' : 'Le résultat apparaîtra ici.'}</p> : <>
          <h2 style={{ color: SENT[result.sentiment].color }}>{SENT[result.sentiment].icon} {SENT[result.sentiment].label}</h2>
          <p>Confiance : <b>{pct(result.confidence)}</b></p>
          <div className="spectrum">{KEYS.map(k => <div key={k} style={{ flexGrow: result.scores[k] ?? 0, background: SENT[k].color }} />)}</div>
          {KEYS.filter(k => result.scores[k] !== undefined).map(k =>
            <div className="row" key={k}><span>{SENT[k].label}</span><b>{pct(result.scores[k]!)}</b></div>)}
        </>}
      </section>
      {toast && <div role="status" className={`toast ${toast.ok ? 'ok' : 'ko'}`}>{toast.msg}</div>}
    </div>
  );
}
