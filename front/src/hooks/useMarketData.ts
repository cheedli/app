import { useState, useEffect } from 'react';
import { apiClient } from '@/services/api';
import type { Stock, MarketIndex } from '@/types';

interface MarketDataState {
  tunindex: MarketIndex | null;
  stocks: Stock[];
  isLoading: boolean;
  error: string | null;
}

export function useMarketData() {
  const [state, setState] = useState<MarketDataState>({
    tunindex: null,
    stocks: [],
    isLoading: true,
    error: null,
  });

  useEffect(() => {
    let isMounted = true;

    async function fetchMarketData() {
      try {
        setState(prev => ({ ...prev, isLoading: true, error: null }));

        // Fetch data in parallel
        const [tunindexData, stocksData] = await Promise.all([
          apiClient.getTunindex(),
          apiClient.getAllStocks(),
        ]);

        if (!isMounted) return;

        setState({
          tunindex: tunindexData as MarketIndex | null,
          stocks: stocksData as Stock[],
          isLoading: false,
          error: null,
        });
      } catch (error) {
        if (!isMounted) return;

        console.error('Failed to fetch market data:', error);
        setState(prev => ({
          ...prev,
          isLoading: false,
          error: error instanceof Error ? error.message : 'Failed to fetch market data',
        }));
      }
    }

    fetchMarketData();

    return () => {
      isMounted = false;
    };
  }, []);

  return state;
}

export function useStockHistory(ticker: string, days: number = 30) {
  const [data, setData] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isMounted = true;

    async function fetchHistory() {
      if (!ticker) return;

      try {
        setIsLoading(true);
        setError(null);

        const historyData = await apiClient.getStockHistory(ticker, days);

        if (!isMounted) return;

        setData((historyData as any[]) || []);
        setIsLoading(false);
      } catch (error) {
        if (!isMounted) return;

        console.error(`Failed to fetch history for ${ticker}:`, error);
        setError(error instanceof Error ? error.message : 'Failed to fetch stock history');
        setIsLoading(false);
      }
    }

    fetchHistory();

    return () => {
      isMounted = false;
    };
  }, [ticker, days]);

  return { data, isLoading, error };
}
