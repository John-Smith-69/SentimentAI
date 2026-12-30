export type Language = 'fr' | 'en' | 'mg';
export type Sentiment = 'positive' | 'negative' | 'neutral';
/** Effet d'un mot : baisse (ou hausse) de la probabilité quand on le retire, entre -1 et 1. */
export interface WordImpact { word: string; impact: number }
export interface Analysis {
  id: number; text: string; language: Language; date: string;
  sentiment: Sentiment; confidence: number; scores: Partial<Record<Sentiment, number>>;
  explanation?: WordImpact[];
}
