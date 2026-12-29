import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { Analysis, Language } from '../types';
import { LANGS } from '../utils';
import { Donut, Empty } from '../components/ui';
export default function Stats({ items }: { items: Analysis[] }) {
  if (!items.length) return <Empty />;
  const langs = (Object.keys(LANGS) as Language[]).map(l => ({ name: LANGS[l], Analyses: items.filter(i => i.language === l).length }));
  const byDay = new Map<string, number>();
  [...items].reverse().forEach(i => { const d = new Date(i.date).toLocaleDateString('fr-FR'); byDay.set(d, (byDay.get(d) ?? 0) + 1); });
  const trend = [...byDay].map(([name, Analyses]) => ({ name, Analyses }));
  return <div className="grid two">
    <section className="card"><h3>Répartition des sentiments</h3><Donut items={items} /></section>
    <section className="card"><h3>Analyses par langue</h3>
      <ResponsiveContainer width="100%" height={240}><BarChart data={langs}><XAxis dataKey="name" /><YAxis allowDecimals={false} /><Tooltip /><Bar dataKey="Analyses" fill="#6d5ae6" radius={6} /></BarChart></ResponsiveContainer></section>
    <section className="card wide"><h3>Évolution par jour</h3>
      <ResponsiveContainer width="100%" height={260}><LineChart data={trend}><CartesianGrid strokeOpacity={.2} /><XAxis dataKey="name" /><YAxis allowDecimals={false} /><Tooltip /><Line dataKey="Analyses" stroke="#3b6cf6" strokeWidth={3} /></LineChart></ResponsiveContainer></section>
  </div>;
}
