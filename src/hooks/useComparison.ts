import { useState, useEffect } from "react";
import type { ComparisonResponse } from "../types";
import { comparisonApi } from "../api/comparisonApi";

export function useComparison(tickers: string[]) {
  const [data, setData] = useState<ComparisonResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    if (!tickers || tickers.length === 0) return;

    setLoading(true);
    setError(null);

    comparisonApi
      .compare(tickers)
      .then((res) => {
        if (mounted) {
          setData(res);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (mounted) {
          setError(err.message || "Failed to compare stocks");
          setLoading(false);
        }
      });

    return () => {
      mounted = false;
    };
  }, [tickers.join(",")]);

  return { data, loading, error };
}

export default useComparison;
