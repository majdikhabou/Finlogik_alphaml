import apiClient from "./client";
import type { Stock, StockHistoryResponse } from "../types";

export const stocksApi = {
  async getAll(): Promise<Stock[]> {
    const res = await apiClient.get<any>("/stocks");
    const data = res.data;
    if (Array.isArray(data)) return data;
    if (data && Array.isArray(data.stocks)) return data.stocks;
    return [];
  },

  async getByTicker(ticker: string): Promise<Stock> {
    const res = await apiClient.get<Stock>(`/stocks/${encodeURIComponent(ticker)}`);
    return res.data;
  },

  async getHistory(ticker: string, period = "1y", interval = "1d"): Promise<StockHistoryResponse> {
    const res = await apiClient.get<StockHistoryResponse>(
      `/stocks/${encodeURIComponent(ticker)}/history?period=${period}&interval=${interval}`
    );
    return res.data;
  },
};

export default stocksApi;
