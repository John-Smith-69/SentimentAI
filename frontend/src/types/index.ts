export type Language = 'fr' | 'en' | 'mg';
export type Sentiment = 'positive' | 'negative' | 'neutral';
export interface Analysis {
  id: number; text: string; language: Language; date: string;
  sentiment: Sentiment; confidence: number; scores: Partial<Record<Sentiment, number>>;
}
