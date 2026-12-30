import type { Analysis, Language, Sentiment } from '../types';

const BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '');
export const HISTORY_LIMIT = 500; // maximum accepté par GET /history

// Les noms de classes dépendent de l'entraînement du modèle : on accepte les variantes courantes.
const LABELS: Record<string, Sentiment> = {
  positive: 'positive', positif: 'positive', pos: 'positive',
  negative: 'negative', negatif: 'negative', neg: 'negative',
  neutral: 'neutral', neutre: 'neutral', neu: 'neutral',
};

function toSentiment(label: string): Sentiment {
  const s = LABELS[String(label).trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu, '')];
  if (!s) throw new Error(`Classe inconnue renvoyée par le modèle : « ${label} ».`);
  return s;
}

interface Row { id: number; text: string; language: Language; sentiment: string; confidence: number }
interface Prediction extends Row { probabilities: Record<string, number>; explanation?: { word: string; impact: number }[] }
interface HistoryRow extends Row { created_at: string }

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, { ...init, signal: AbortSignal.timeout(20000) });
  } catch {
    throw new Error('Serveur injoignable. Vérifiez que le backend FastAPI est démarré.');
  }
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    if (typeof data?.detail === 'string') throw new Error(data.detail);
    // Sans détail JSON, l'erreur vient en général du relais : backend arrêté ou injoignable.
    throw new Error(`Serveur indisponible (code ${res.status}). Vérifiez que le backend FastAPI est démarré.`);
  }
  if (!data) throw new Error('Réponse du serveur au format inattendu.');
  return data as T;
}

// Le backend exprime les pourcentages de 0 à 100, l'interface de 0 à 1.
const toAnalysis = (r: Row, date: string): Analysis => ({
  id: r.id, text: r.text, language: r.language, date,
  sentiment: toSentiment(r.sentiment), confidence: r.confidence / 100, scores: {},
});

export async function analyze(text: string, language: Language): Promise<Analysis> {
  const data = await request<Prediction>('/predict', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, language }),
  });
  const scores: Analysis['scores'] = {};
  for (const [label, value] of Object.entries(data.probabilities)) scores[toSentiment(label)] = value / 100;
  return { ...toAnalysis(data, new Date().toISOString()), scores, explanation: data.explanation };
}

export async function fetchHistory(): Promise<Analysis[]> {
  const data = await request<{ analyses: HistoryRow[] }>(`/history?limit=${HISTORY_LIMIT}`);
  return data.analyses.map(r => toAnalysis(r, r.created_at));
}

export const deleteAnalysis = (id: number) => request(`/history/${id}`, { method: 'DELETE' });
