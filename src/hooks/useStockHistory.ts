import { useState, useEffect } from "react";
import type { StockHistoryResponse } from "../types";
import { stocksApi } from "../api/stocksApi";

export function useStockHistory(ticker: string, period = "1y", interval = "1d") {
  const [data, setData] = useState<StockHistoryResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    if (!ticker) return;

    setLoading(true);
    setError(null);

    stocksApi
      .getHistory(ticker, period, interval)
      .then((res) => {
        if (mounted) {
          setData(res);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (mounted) {
          setError(err.message || "Failed to fetch stock history");
          setLoading(false);
        }
      });

    return () => {
      mounted = false;
    };
  }, [ticker, period, interval]);

  return { data, loading, error };
}

export default useStockHistory;
