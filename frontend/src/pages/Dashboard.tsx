import type { Analysis } from '../types';
import { distribution } from '../utils';
import { Donut, Empty, List } from '../components/ui';
export default function Dashboard({ items }: { items: Analysis[] }) {
  return <>
    <div className="grid four">
      {[{ name: 'Analyses', value: items.length, color: 'var(--accent)' }, ...distribution(items)].map(c =>
        <div className="card stat" key={c.name} style={{ borderTopColor: c.color }}><span className="muted">{c.name}</span><b>{c.value}</b></div>)}
    </div>
    {!items.length ? <Empty /> : <div className="grid two">
      <section className="card"><h3>Répartition</h3><Donut items={items} /></section>
      <section className="card"><h3>Dernières analyses</h3><List items={items.slice(0, 4)} /></section>
    </div>}
  </>;
}
