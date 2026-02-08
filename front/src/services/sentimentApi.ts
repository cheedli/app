/**
 * Sentiment Analysis API Service
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface Company {
  company_id: number;
  company_name: string;
}

export interface SentimentScores {
  negative: number;
  neutral: number;
  positive: number;
}

export interface OverallSentiment {
  label: 'positive' | 'neutral' | 'negative';
  score: number;
  scores: SentimentScores;
  weighted_score: number;
}

export interface PhraseAnalysis {
  phrase: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  score: number;
  scores: SentimentScores;
}

export interface SentimentMetadata {
  total_phrases: number;
  positive_phrases: number;
  neutral_phrases: number;
  negative_phrases: number;
}

export interface ArticleSentiment {
  phrases: PhraseAnalysis[];
  overall_sentiment: OverallSentiment;
  metadata: SentimentMetadata;
}

export interface Article {
  id: string;
  source: string;
  source_file: string;
  title: string;
  description: string;
  snippet: string;
  published_at: string;
  datetime: string;
  quote_raw: string;
  url: string;
  page: string;
  content: string;
  date: string;
  matched_company_id?: number;
  matched_company_name?: string;
  sentiment?: ArticleSentiment;
}

export interface DailySentimentScore {
  company: string;
  company_id: number;
  date: string;
  article_count: number;
  average_sentiment: number;
  sentiment_distribution: {
    positive: number;
    neutral: number;
    negative: number;
  };
  confidence: number;
}

export interface CompanyDailyScores {
  company: Company;
  scores: DailySentimentScore[];
}

/**
 * Get list of all companies
 */
export async function getCompanies(): Promise<Company[]> {
  const response = await fetch(`${API_BASE_URL}/api/sentiment/companies`);

  if (!response.ok) {
    throw new Error('Failed to fetch companies');
  }

  const data = await response.json();
  return data.companies;
}

/**
 * Get news articles with optional filtering
 */
export async function getNews(params: {
  company_id?: number;
  start_date?: string;
  end_date?: string;
  limit?: number;
  with_sentiment?: boolean;
}): Promise<{ total: number; articles: Article[] }> {
  const queryParams = new URLSearchParams();

  if (params.company_id !== undefined) {
    queryParams.append('company_id', params.company_id.toString());
  }
  if (params.start_date) {
    queryParams.append('start_date', params.start_date);
  }
  if (params.end_date) {
    queryParams.append('end_date', params.end_date);
  }
  if (params.limit !== undefined) {
    queryParams.append('limit', params.limit.toString());
  }
  if (params.with_sentiment !== undefined) {
    queryParams.append('with_sentiment', params.with_sentiment.toString());
  }

  const response = await fetch(`${API_BASE_URL}/api/sentiment/news?${queryParams}`);

  if (!response.ok) {
    throw new Error('Failed to fetch news');
  }

  return response.json();
}

/**
 * Get sentiment analysis for a specific article
 */
export async function getArticleSentiment(articleId: string): Promise<{
  article_id: string;
  article: Article;
  sentiment: ArticleSentiment;
}> {
  const response = await fetch(
    `${API_BASE_URL}/api/sentiment/news/${encodeURIComponent(articleId)}/sentiment`
  );

  if (!response.ok) {
    throw new Error('Failed to fetch article sentiment');
  }

  return response.json();
}

/**
 * Get daily sentiment scores aggregated by company
 */
export async function getDailySentimentScores(params: {
  company_id?: number;
  start_date?: string;
  end_date?: string;
}): Promise<{
  date_range: { start: string; end: string };
  company?: Company;
  daily_scores?: DailySentimentScore[];
  companies?: CompanyDailyScores[];
}> {
  const queryParams = new URLSearchParams();

  if (params.company_id !== undefined) {
    queryParams.append('company_id', params.company_id.toString());
  }
  if (params.start_date) {
    queryParams.append('start_date', params.start_date);
  }
  if (params.end_date) {
    queryParams.append('end_date', params.end_date);
  }

  const response = await fetch(
    `${API_BASE_URL}/api/sentiment/daily-scores?${queryParams}`
  );

  if (!response.ok) {
    throw new Error('Failed to fetch daily sentiment scores');
  }

  return response.json();
}

/**
 * Analyze arbitrary text
 */
export async function analyzeText(text: string): Promise<ArticleSentiment> {
  const response = await fetch(`${API_BASE_URL}/api/sentiment/analyze?text=${encodeURIComponent(text)}`, {
    method: 'POST',
  });

  if (!response.ok) {
    throw new Error('Failed to analyze text');
  }

  return response.json();
}
