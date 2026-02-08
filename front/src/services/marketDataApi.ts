/**
 * Market Data API Service
 * Real BVMT stock prices and market data
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface StockPrice {
  date: string;
  code: string;
  name: string;
  open: number;
  close: number;
  low: number;
  high: number;
  volume: number;
  transactions: number;
  capital: number;
  group: string;
  prev_close: number;
  change: number;
  change_pct: number;
}

export interface TunindexData {
  value: number;
  change: number;
  change_pct: number;
  date: string;
}

export interface MarketSummary {
  total_stocks: number;
  advancing: number;
  declining: number;
  unchanged: number;
  total_volume: number;
  total_capital: number;
  total_transactions: number;
}

/**
 * Get TUNINDEX value
 */
export async function getTunindex(): Promise<TunindexData> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/tunindex`);

  if (!response.ok) {
    throw new Error('Failed to fetch TUNINDEX');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Get market summary
 */
export async function getMarketSummary(): Promise<MarketSummary> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/summary`);

  if (!response.ok) {
    throw new Error('Failed to fetch market summary');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Get latest prices
 */
export async function getLatestPrices(limit: number = 50): Promise<StockPrice[]> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/latest-prices?limit=${limit}`);

  if (!response.ok) {
    throw new Error('Failed to fetch latest prices');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Get top gainers
 */
export async function getTopGainers(limit: number = 10): Promise<StockPrice[]> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/top-gainers?limit=${limit}`);

  if (!response.ok) {
    throw new Error('Failed to fetch top gainers');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Get top losers
 */
export async function getTopLosers(limit: number = 10): Promise<StockPrice[]> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/top-losers?limit=${limit}`);

  if (!response.ok) {
    throw new Error('Failed to fetch top losers');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Get most traded stocks
 */
export async function getMostTraded(limit: number = 10, by: 'capital' | 'volume' = 'capital'): Promise<StockPrice[]> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/most-traded?limit=${limit}&by=${by}`);

  if (!response.ok) {
    throw new Error('Failed to fetch most traded');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Get stock history
 */
export async function getStockHistory(
  code: string,
  startDate?: string,
  endDate?: string,
  limit: number = 365
): Promise<StockPrice[]> {
  let url = `${API_BASE_URL}/api/market-data/stock/${code}/history?limit=${limit}`;

  if (startDate) {
    url += `&start_date=${startDate}`;
  }

  if (endDate) {
    url += `&end_date=${endDate}`;
  }

  const response = await fetch(url);

  if (!response.ok) {
    throw new Error('Failed to fetch stock history');
  }

  const result = await response.json();
  return result.data;
}

/**
 * Search stocks
 */
export async function searchStocks(query: string): Promise<StockPrice[]> {
  const response = await fetch(`${API_BASE_URL}/api/market-data/stocks/search?q=${encodeURIComponent(query)}`);

  if (!response.ok) {
    throw new Error('Failed to search stocks');
  }

  const result = await response.json();
  return result.data;
}
