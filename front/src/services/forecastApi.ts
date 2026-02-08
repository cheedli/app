/**
 * Module 1 – Forecast API (XGBoost predictions)
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface ForecastUniverseItem {
  ticker: string;
  last_price?: number;
  last_date?: string;
  has_models: boolean;
}

export interface ForecastDay {
  jour: string;
  Prix_Prevu: number;
  Direction: 'UP' | 'DOWN';
  Confiance: string;
  Prob_Liquidite_Elevee: string;
  Signal: 'ACHAT' | 'CONSERVER';
  IC_95_Bas: number;
  IC_95_Haut: number;
}

export async function getUniverse(): Promise<ForecastUniverseItem[]> {
  const res = await fetch(`${API_BASE_URL}/api/universe`);
  if (!res.ok) throw new Error(res.statusText || 'Failed to fetch universe');
  return res.json();
}

export async function getForecast(ticker: string): Promise<ForecastDay[]> {
  const encoded = encodeURIComponent(ticker);
  const res = await fetch(`${API_BASE_URL}/api/forecast/${encoded}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || res.statusText || 'Failed to fetch forecast');
  }
  return res.json();
}

export async function getPerformance(ticker: string): Promise<Record<string, unknown>> {
  const encoded = encodeURIComponent(ticker);
  const res = await fetch(`${API_BASE_URL}/api/performance/${encoded}`);
  if (!res.ok) return {};
  return res.json();
}

export async function getBacktest(ticker: string): Promise<Record<string, unknown>> {
  const encoded = encodeURIComponent(ticker);
  const res = await fetch(`${API_BASE_URL}/api/backtest/${encoded}`);
  if (!res.ok) return {};
  return res.json();
}
