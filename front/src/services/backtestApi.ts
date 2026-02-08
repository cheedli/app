/**
 * Backtesting API Service
 * Real BVMT backtesting with historical data
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export interface BacktestStrategy {
  id: string;
  name: string;
  description: string;
  parameters: {
    [key: string]: {
      default: number;
      min: number;
      max: number;
    };
  };
}

export interface StockInfo {
  code: string;
  name: string;
  last_price: number;
  volume: number;
}

export interface BacktestRequest {
  stock_code: string;
  strategy: string;
  start_date?: string;
  end_date?: string;
  initial_capital?: number;
  commission?: number;
  slippage?: number;
  fast_period?: number;
  slow_period?: number;
  rsi_period?: number;
  rsi_oversold?: number;
  rsi_overbought?: number;
  macd_fast?: number;
  macd_slow?: number;
  macd_signal?: number;
  bb_period?: number;
  bb_std?: number;
}

export interface Trade {
  entry_date: string;
  exit_date?: string | null;
  entry_price: number;
  exit_price?: number | null;
  shares: number;
  type: string;
  pnl: number;
  pnl_pct: number;
  status: string;
}

export interface BacktestResult {
  success: boolean;
  stock_code: string;
  strategy: string;
  parameters: {
    [key: string]: any;
  };
  period: {
    start: string;
    end: string;
    days: number;
  };
  performance: {
    initial_capital: number;
    final_capital: number;
    total_return: number;
    total_return_pct: number;
    sharpe_ratio: number;
    max_drawdown: number;
    max_drawdown_pct: number;
  };
  trades: {
    total: number;
    winning: number;
    losing: number;
    win_rate: number;
    avg_win: number;
    avg_loss: number;
    profit_factor: number;
  };
  trade_list: Trade[];
  equity_curve: Array<{
    date: string;
    value?: number;
    equity?: number;
    cash?: number;
    position_value?: number;
  }>;
}

/**
 * Get available backtesting strategies
 */
export async function getStrategies(): Promise<BacktestStrategy[]> {
  const response = await fetch(`${API_BASE_URL}/api/backtest-real/strategies`);

  if (!response.ok) {
    throw new Error('Failed to fetch strategies');
  }

  const result = await response.json();
  return result.strategies;
}

/**
 * Get stocks available for backtesting
 */
export async function getBacktestStocks(): Promise<StockInfo[]> {
  const response = await fetch(`${API_BASE_URL}/api/backtest-real/stocks`);

  if (!response.ok) {
    throw new Error('Failed to fetch stocks');
  }

  const result = await response.json();
  return result.stocks;
}

/**
 * Run a backtest
 */
export async function runBacktest(request: BacktestRequest): Promise<BacktestResult> {
  const response = await fetch(`${API_BASE_URL}/api/backtest-real/run`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to run backtest');
  }

  return await response.json();
}
