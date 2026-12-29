import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import type { Analysis } from '../types';
import { distribution, SENT, LANGS, pct, day } from '../utils';

export const Badge = ({ s }: { s: Analysis['sentiment'] }) =>
  <span className="badge" style={{ color: SENT[s].color }}>{SENT[s].icon} {SENT[s].label}</span>;

export const Empty = () => <p className="card muted">Aucune analyse pour le moment. Ouvrez « Analyser » pour commencer.</p>;

export const Donut = ({ items }: { items: Analysis[] }) => (
  <ResponsiveContainer width="100%" height={240}>
    <PieChart>
      <Pie data={distribution(items)} dataKey="value" innerRadius={55} outerRadius={85}>
        {distribution(items).map(d => <Cell key={d.key} fill={d.color} />)}
      </Pie>
      <Tooltip /><Legend />
    </PieChart>
  </ResponsiveContainer>
);

export const List = ({ items, onSelect }: { items: Analysis[]; onSelect?: (a: Analysis) => void }) => (
  <ul className="list">{items.map(a => (
    <li key={a.id}>
      <button onClick={() => onSelect?.(a)} disabled={!onSelect}>
        <span className="text">{a.text}</span>
        <span className="muted">{LANGS[a.language]}, {day(a.date)}</span>
        <span><Badge s={a.sentiment} /> {pct(a.confidence)}</span>
      </button>
    </li>))}
  </ul>
);
