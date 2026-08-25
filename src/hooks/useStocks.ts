import { useState, useEffect, useCallback } from "react";
import type { Stock } from "../types";
import { getAllStocks, toggleFavorite } from "../services/predictionService";

let cachedStocks: Stock[] | null = null;

export function useStocks() {
  const [stocks, setStocks] = useState<Stock[]>(cachedStocks || []);
  const [loading, setLoading] = useState(!cachedStocks);

  useEffect(() => {
    let mounted = true;
    getAllStocks().then(data => {
      if (!mounted) return;
      cachedStocks = data;
      setStocks(data);
      setLoading(false);
    });
    return () => {
      mounted = false;
    };
  }, []);

  const handleToggleFavorite = useCallback(async (id: string) => {
    const updated = await toggleFavorite(id);
    if (updated) {
      setStocks(prev => {
        const next = prev.map(stock => stock.id === id ? updated : stock);
        cachedStocks = next;
        return next;
      });
    }
  }, []);

  const refresh = useCallback(async () => {
    setLoading(true);
    const data = await getAllStocks();
    cachedStocks = data;
    setStocks(data);
    setLoading(false);
  }, []);

  return { stocks, loading, toggleFavorite: handleToggleFavorite, refresh };
}

