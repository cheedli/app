// API Client for BVMT Trading Assistant Backend

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class APIClient {
  private baseURL: string;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options?.headers,
        },
      });

      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
      throw error;
    }
  }

  // Market endpoints
  async getMarketOverview() {
    return this.request('/api/market/overview');
  }

  async getTunindex() {
    return this.request('/api/market/tunindex');
  }

  // Stocks endpoints
  async getAllStocks() {
    return this.request('/api/stocks/all');
  }

  async getStock(ticker: string) {
    return this.request(`/api/stocks/${ticker}`);
  }

  async getStockHistory(ticker: string, days: number = 30) {
    return this.request(`/api/stocks/${ticker}/history?days=${days}`);
  }

  // News endpoints
  async getNews(limit: number = 50, ticker?: string) {
    const params = new URLSearchParams({ limit: limit.toString() });
    if (ticker) params.append('ticker', ticker);
    return this.request(`/api/news?${params}`);
  }

  // Forex endpoints
  async getForexRates() {
    return this.request('/api/forex/rates');
  }

  // Portfolio endpoints
  async getPortfolio() {
    return this.request('/api/portfolio');
  }

  // Decision endpoints
  async getDecision(ticker: string) {
    return this.request(`/api/decision/${ticker}`);
  }

  // Health check
  async healthCheck() {
    return this.request('/health');
  }
}

export const apiClient = new APIClient();
export default apiClient;
