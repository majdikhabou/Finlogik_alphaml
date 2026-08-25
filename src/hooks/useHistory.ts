import { useState, useEffect, useCallback } from "react";
import historyApi from "../api/historyApi";
import type { UnifiedHistoryItem } from "../types";

export function useHistory(filterType = "all") {
  const [data, setData] = useState<UnifiedHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await historyApi.getHistory(filterType);
      setData(res);
    } catch (err) {
      console.warn("Could not fetch history from backend:", err);
      setError("Impossible de charger l'historique.");
    } finally {
      setLoading(false);
    }
  }, [filterType]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  return { data, loading, error, refetch: fetchHistory };
}
