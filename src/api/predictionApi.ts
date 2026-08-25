import apiClient from "./client";
import type { PredictionResponse, ForecastPoint, BatchPredictionResponse } from "../types";

export const predictionApi = {
  async predict(ticker: string, horizon = 5): Promise<PredictionResponse> {
    const res = await apiClient.post<PredictionResponse>("/predictions", {
      ticker,
      horizon,
    });
    return res.data;
  },

  async predictBatch(tickers: string[], horizon = 5): Promise<BatchPredictionResponse> {
    const res = await apiClient.post<BatchPredictionResponse>("/predictions/batch", {
      tickers,
      horizon,
    });
    return res.data;
  },

  async getForecast(ticker: string, horizon = 5): Promise<ForecastPoint[]> {
    const res = await apiClient.get<ForecastPoint[]>(
      `/predictions/${encodeURIComponent(ticker)}?horizon=${horizon}`
    );
    return res.data;
  },
};

export default predictionApi;
