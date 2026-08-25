import apiClient from "./client";
import type { ComparisonResponse } from "../types";

export const comparisonApi = {
  async compare(tickers: string[]): Promise<ComparisonResponse> {
    try {
      const res = await apiClient.post<ComparisonResponse>("/comparison", {
        tickers,
      });
      return res.data;
    } catch (err) {
      console.warn("POST /comparison failed, trying GET /comparison fallback...", err);
      return this.getComparison(tickers);
    }
  },

  async getComparison(tickers: string[]): Promise<ComparisonResponse> {
    const query = tickers.join(",");
    const res = await apiClient.get<ComparisonResponse>(`/comparison?tickers=${encodeURIComponent(query)}`);
    return res.data;
  },
};

export default comparisonApi;

