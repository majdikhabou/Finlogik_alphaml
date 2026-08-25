export type Prediction = "Hausse" | "Baisse";
export type Plan = "visitor" | "free" | "premium";
export type Sector =
  | "Technologie"
  | "Finance"
  | "Santé"
  | "Industrie"
  | "Services publics"
  | "Crypto-monnaies";

export type FilterType = "Tous" | "Hausse" | "Baisse" | "Favoris";

export interface Stock {
  id: string;
  ticker: string;
  company: string;
  sector: Sector;
  price: number;
  dayChange: number;
  quarterChange: number;
  rsi: number;
  prediction: Prediction;
  confidence: number;
  isFavorite: boolean;
  seed: number;
  volatility?: number;
  high52?: number;
  low52?: number;
  volume?: number;
}

export interface PricePoint {
  date: string;
  open: number;
  close: number;
  high: number;
  low: number;
  volume: number;
}

export interface ForecastPoint {
  day: string;
  price: number;
  upper: number;
  lower: number;
  changePct: number;
}

export interface HistoryEntry {
  id: string;
  ticker: string;
  date: string;
  predicted: Prediction;
  actual: Prediction;
  confidence: number;
}

export interface Alert {
  id: string;
  ticker: string;
  from: Prediction;
  to: Prediction;
  timeAgo: string;
  confidence: number;
}

export interface SectorStats {
  sector: Sector;
  performance: number;
  count: number;
  bullish: number;
  bearish: number;
  stable: number;
  avgConfidence: number;
  color: string;
}

export interface ModelAccuracyPoint {
  week: string;
  accuracy: number;
}

export interface ComparisonPoint {
  date: string;
  [ticker: string]: number | string;
}

export interface RiskManagement {
  take_profit: number | null;
  stop_loss: number | null;
  risk_reward: number | null;
}

export interface ModelMetadata {
  model_version?: string;
  algorithm?: string;
  algorithm_code?: string;
  training_date?: string;
  horizon_days?: number;
  threshold_percent?: number;
  accuracy?: number;
  f1_score?: number;
  precision?: number;
  recall?: number;
  train_samples?: number;
  test_samples?: number;
  tickers_trained?: string[];
}

export interface ModelInfo {
  status: string;
  metadata: ModelMetadata;
  features: string[];
  features_count: number;
}

export interface Probabilities {
  BUY: number;
  HOLD: number;
  SELL: number;
}

export interface ModelDetails {
  name: string;
  version: string;
}

export interface PredictionResponse {
  ticker: string;
  prediction: string;
  signal: "BUY" | "HOLD" | "SELL";
  confidence: number;
  probabilities?: Probabilities;
  model?: ModelDetails;
  current_price: number;
  predicted_price: number;
  variation_percent: number;
  horizon_days: number;
  timestamp: string;
  risk_management: RiskManagement;
}

export interface BatchPredictionResponse {
  predictions: PredictionResponse[];
}

export interface StockHistoryResponse {
  ticker: string;
  period: string;
  interval: string;
  data: PricePoint[];
}

export interface ComparisonItem {
  ticker: string;
  signal: "BUY" | "HOLD" | "SELL";
  confidence: number;
  current_price: number;
  prediction: string;
  day_change?: number;
}

export interface ComparisonResponse {
  results: ComparisonItem[];
}

export interface UnifiedHistoryItem {
  id: string;
  type: "prediction" | "comparison";
  timestamp: string;
  date: string;
  ticker?: string;
  tickers?: string[];
  current_price?: number;
  predicted_price?: number;
  signal?: string;
  confidence?: number;
  horizon_days?: number;
  prediction?: string;
  summary?: string;
  results?: ComparisonItem[];
}


