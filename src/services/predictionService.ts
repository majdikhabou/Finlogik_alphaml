/**
 * Prediction service — proxies React components to FastAPI backend API endpoints,
 * with fallback to local utilities if backend is unreachable.
 */
import type { Stock, HistoryEntry, Alert, ForecastPoint, SectorStats, PredictionResponse } from "../types";
import { stocksApi } from "../api/stocksApi";
import { predictionApi } from "../api/predictionApi";
import { sectorsApi } from "../api/sectorsApi";
import { STOCKS, HISTORY_ENTRIES, ALERTS, SECTORS, generateForecast } from "../utils/data";

export async function getPrediction(ticker: string, horizon = 5): Promise<PredictionResponse | null> {
  try {
    return await predictionApi.predict(ticker, horizon);
  } catch (err) {
    console.warn("Prediction API error for", ticker, err);
    return null;
  }
}

export async function getBatchPredictions(tickers: string[], horizon = 5): Promise<PredictionResponse[]> {
  try {
    const res = await predictionApi.predictBatch(tickers, horizon);
    return res.predictions || [];
  } catch (err) {
    console.warn("Batch prediction API error:", err);
    return [];
  }
}

const FAVORITES_KEY = "trading_ai_favorites";

function getSavedFavorites(): Set<string> {
  try {
    const saved = localStorage.getItem(FAVORITES_KEY);
    return saved ? new Set(JSON.parse(saved)) : new Set();
  } catch {
    return new Set();
  }
}

function saveFavorites(favSet: Set<string>) {
  try {
    localStorage.setItem(FAVORITES_KEY, JSON.stringify(Array.from(favSet)));
  } catch {}
}

export async function getAllStocks(): Promise<Stock[]> {
  const savedFavs = getSavedFavorites();
  let result: Stock[] = [];

  try {
    const data = await stocksApi.getAll();
    const list = Array.isArray(data) ? data : (data as any)?.stocks;
    if (Array.isArray(list) && list.length > 0) {
      result = list;
    } else {
      result = STOCKS;
    }
  } catch (err) {
    console.warn("Using local stocks fallback:", err);
    result = STOCKS;
  }

  return result.map(stock => ({
    ...stock,
    isFavorite: savedFavs.has(stock.id) || savedFavs.has(stock.ticker) || stock.isFavorite,
  }));
}

export async function getStockByTicker(ticker: string): Promise<Stock | null> {
  const savedFavs = getSavedFavorites();
  let stock: Stock | null = null;

  try {
    const data = await stocksApi.getByTicker(ticker);
    if (data) stock = data;
    else stock = STOCKS.find(s => s.ticker.toUpperCase() === ticker.toUpperCase()) || null;
  } catch (err) {
    console.warn("Using local stock fallback for", ticker, err);
    stock = STOCKS.find(s => s.ticker.toUpperCase() === ticker.toUpperCase()) || null;
  }

  if (stock) {
    return {
      ...stock,
      isFavorite: savedFavs.has(stock.id) || savedFavs.has(stock.ticker) || stock.isFavorite,
    };
  }
  return null;
}

export async function toggleFavorite(id: string): Promise<Stock | null> {
  const savedFavs = getSavedFavorites();
  const all = await getAllStocks();
  const target = all.find(s => s.id === id || s.ticker === id);

  if (target) {
    const newFavState = !target.isFavorite;
    if (newFavState) {
      savedFavs.add(target.id);
      savedFavs.add(target.ticker);
    } else {
      savedFavs.delete(target.id);
      savedFavs.delete(target.ticker);
    }
    saveFavorites(savedFavs);

    // Update in-memory fallback object as well
    const memoryStock = STOCKS.find(s => s.id === id || s.ticker === id);
    if (memoryStock) {
      memoryStock.isFavorite = newFavState;
    }

    return {
      ...target,
      isFavorite: newFavState,
    };
  }

  return null;
}

export async function getAllHistory(): Promise<HistoryEntry[]> {
  return HISTORY_ENTRIES;
}

export async function getHistoryByTicker(ticker: string): Promise<HistoryEntry[]> {
  return HISTORY_ENTRIES.filter(h => h.ticker.toUpperCase() === ticker.toUpperCase());
}

export async function getAlerts(): Promise<Alert[]> {
  return ALERTS;
}

export async function dismissAlert(id: string): Promise<Alert[]> {
  return ALERTS.filter(a => a.id !== id);
}

export async function getForecast(ticker: string, horizon = 5): Promise<ForecastPoint[]> {
  try {
    const points = await predictionApi.getForecast(ticker, horizon);
    if (points && points.length > 0) return points;
    const stock = STOCKS.find(s => s.ticker.toUpperCase() === ticker.toUpperCase()) || STOCKS[0];
    return generateForecast(stock, horizon);
  } catch (err) {
    console.warn("Using local forecast fallback for", ticker, err);
    const stock = STOCKS.find(s => s.ticker.toUpperCase() === ticker.toUpperCase()) || STOCKS[0];
    return generateForecast(stock, horizon);
  }
}

export async function getSectorStats(): Promise<SectorStats[]> {
  try {
    const data = await sectorsApi.getSectors();
    if (data && data.length > 0) return data;
    return SECTORS;
  } catch (err) {
    console.warn("Using local sectors fallback:", err);
    return SECTORS;
  }
}
