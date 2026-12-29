import { useState } from 'react';
import type { Analysis } from '../types';
import { LANGS, SENT, day, pct } from '../utils';
import { Badge, Empty, List } from '../components/ui';
export default function History({ items, remove, clear }: { items: Analysis[]; remove: (id: number) => Promise<void>; clear: () => Promise<void> }) {
  const [sel, setSel] = useState<Analysis | null>(null);
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function run(action: () => Promise<void>) {
    setBusy(true); setError(null);
    try { await action(); setSel(null); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); setConfirm(false); }
  }
  if (!items.length) return <Empty />;
  return <>
    {error && <p className="card" role="alert">{error}</p>}
    {sel && <section className="card">
      <div className="row"><Badge s={sel.sentiment} /><button className="ghost" onClick={() => setSel(null)}>Fermer</button></div>
      <p className="full">{sel.text}</p>
      <p className="muted">{LANGS[sel.language]}, {day(sel.date)}. Confiance : {pct(sel.confidence)}</p>
      <button className="ghost" disabled={busy} onClick={() => run(() => remove(sel.id))}>Supprimer cette analyse</button>
    </section>}
    <section className="card">
      <List items={items} onSelect={a => { setSel(a); scrollTo(0, 0); }} />
      <button className="ghost" disabled={busy} onClick={() => { if (confirm) run(clear); else setConfirm(true); }}>
        {confirm ? 'Confirmer l’effacement' : 'Effacer l’historique'}</button>
    </section>
  </>;
}
