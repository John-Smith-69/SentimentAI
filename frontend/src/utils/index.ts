import type { Analysis, Language, Sentiment } from '../types';
export const LANGS: Record<Language, string> = { fr: '🇫🇷 Français', en: '🇬🇧 Anglais', mg: '🇲🇬 Malagasy' };
export const SENT: Record<Sentiment, { label: string; color: string; icon: string }> = {
  positive: { label: 'Positif', color: '#12a36d', icon: '😊' },
  negative: { label: 'Négatif', color: '#e0455a', icon: '🙁' },
  neutral: { label: 'Neutre', color: '#d99a0b', icon: '😐' },
};
export const KEYS = Object.keys(SENT) as Sentiment[];
export const pct = (n: number) => `${(n * 100).toFixed(1)} %`;
export const day = (d: string) => new Date(d).toLocaleString('fr-FR', { dateStyle: 'medium', timeStyle: 'short' });
export const distribution = (items: Analysis[]) =>
  KEYS.map(k => ({ key: k, name: SENT[k].label, value: items.filter(i => i.sentiment === k).length, color: SENT[k].color }));
