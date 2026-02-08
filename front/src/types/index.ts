// InvestIQ - Type Definitions

// Market Data Types
export interface Stock {
  ticker: string;
  name: string;
  sector: string;
  lastPrice: number;
  change: number;
  changePercent: number;
  volume: number;
  bid: number;
  ask: number;
  spread: number;
  liquidity: 'high' | 'medium' | 'low';
  sparkline: number[];
}

export interface MarketIndex {
  name: string;
  value: number;
  change: number;
  changePercent: number;
  volume: number;
  high?: number;
  low?: number;
  marketCap?: number;
  timestamp?: string;
  advanceDecline: {
    advancing: number;
    declining: number;
    unchanged: number;
  };
}

export interface CandlestickData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface ForecastData {
  day: string;
  predictedClose: number;
  predictedVolume: number;
  confidence: number;
  lowerBound: number;
  upperBound: number;
}

// Sentiment Types
export interface NewsArticle {
  id: string;
  title: string;
  source: string;
  date: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  sentimentScore: number;
  tickers: string[];
  summary: string;
}

export interface SentimentData {
  date: string;
  positive: number;
  neutral: number;
  negative: number;
  overall: number;
}

// Anomaly Types
export interface AnomalyEvent {
  id: string;
  timestamp: string;
  ticker: string;
  type: 'volume_spike' | 'price_jump' | 'no_news_move' | 'suspicious_pattern';
  severity: 'low' | 'medium' | 'high' | 'critical';
  description: string;
  value: number;
  threshold: number;
  recommendedAction: string;
}

// Portfolio Types
export interface Position {
  ticker: string;
  name: string;
  quantity: number;
  avgPrice: number;
  lastPrice: number;
  marketValue: number;
  pnl: number;
  pnlPercent: number;
  riskScore: number;
  liquidityScore: number;
  sector: string;
}

export interface Portfolio {
  totalValue: number;
  totalPnl: number;
  totalPnlPercent: number;
  sharpeRatio: number;
  maxDrawdown: number;
  positions: Position[];
  allocation: {
    sector: Record<string, number>;
    asset: Record<string, number>;
  };
}

// Alert Types
export interface AlertRule {
  id: string;
  name: string;
  type: 'volume_spike' | 'price_jump' | 'sentiment_shift' | 'liquidity_drop' | 'drawdown' | 'manipulation';
  threshold: number;
  tickers: string[];
  enabled: boolean;
  channels: ('in_app' | 'email' | 'sms' | 'push')[];
}

export interface Alert {
  id: string;
  ruleId: string;
  timestamp: string;
  ticker: string;
  message: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  read: boolean;
}

// AI Model Types
export interface AIModel {
  id: string;
  name: string;
  type: 'forecast' | 'sentiment' | 'anomaly' | 'decision' | 'liquidity';
  description: string;
  status: 'active' | 'training' | 'inactive';
  lastTrained: string;
  datasetCoverage: string;
  metrics: {
    accuracy?: number;
    precision?: number;
    recall?: number;
    f1Score?: number;
    rmse?: number;
    mae?: number;
    directionalAccuracy?: number;
  };
  driftStatus: 'stable' | 'warning' | 'critical';
}

// Decision Types
export interface Decision {
  ticker: string;
  recommendation: 'buy' | 'sell' | 'hold';
  confidence: number;
  rationale: string;
  keyDrivers: {
    factor: string;
    weight: number;
    contribution: number;
  }[];
  guardrails: {
    liquidityCheck: boolean;
    confidenceCheck: boolean;
    volatilityCheck: boolean;
  };
}

// Strategy Types
export interface Strategy {
  id: string;
  name: string;
  description: string;
  type: 'rule_based' | 'sentiment' | 'anomaly' | 'optimization';
  parameters: Record<string, number | string>;
}

export interface BacktestResult {
  strategyId: string;
  startDate: string;
  endDate: string;
  initialCapital: number;
  finalCapital: number;
  totalReturn: number;
  annualizedReturn: number;
  volatility: number;
  sharpeRatio: number;
  maxDrawdown: number;
  winRate: number;
  trades: number;
  equityCurve: { date: string; value: number }[];
}

// User Types
export interface User {
  id: string;
  email: string;
  name: string;
  language: 'fr' | 'ar' | 'en';
  riskProfile: 'conservative' | 'moderate' | 'aggressive';
  goals: {
    capital: number;
    horizon: number;
    maxRisk: number;
    sectors: string[];
    exclusions: string[];
  };
  demoMode: boolean;
}

// UI Types
export interface NavItem {
  id: string;
  label: string;
  labelAr: string;
  icon: string;
  path: string;
}

export type Theme = 'light' | 'dark' | 'system';
export type Language = 'fr' | 'ar' | 'en';
