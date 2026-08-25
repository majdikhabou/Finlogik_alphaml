import { useState, useEffect, useCallback } from "react";
import apiClient from "../api/client";
import type { ModelInfo } from "../types";

let cachedModelInfo: ModelInfo | null = null;

export function useModelInfo() {
  const [data, setData] = useState<ModelInfo | null>(cachedModelInfo);
  const [loading, setLoading] = useState(!cachedModelInfo);
  const [error, setError] = useState<string | null>(null);

  const fetchModelInfo = useCallback(async () => {
    if (!cachedModelInfo) setLoading(true);
    setError(null);
    try {
      const res = await apiClient.get<ModelInfo>("/model/info");
      cachedModelInfo = res.data;
      setData(res.data);
    } catch (err) {
      console.warn("Could not fetch model info from backend:", err);
      setError("Impossible de contacter le serveur d'IA.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchModelInfo();
  }, [fetchModelInfo]);

  return { data, loading, error, refetch: fetchModelInfo };
}

