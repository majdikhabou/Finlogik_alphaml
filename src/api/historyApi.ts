import apiClient from "./client";
import type { UnifiedHistoryItem } from "../types";

export const historyApi = {
  async getHistory(filterType = "all"): Promise<UnifiedHistoryItem[]> {
    const res = await apiClient.get<UnifiedHistoryItem[]>(`/history?filter_type=${encodeURIComponent(filterType)}`);
    return res.data;
  },
};

export default historyApi;
