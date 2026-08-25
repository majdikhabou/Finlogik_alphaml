import { useState, useEffect } from "react";
import type { PredictionResponse } from "../types";
import { predictionApi } from "../api/predictionApi";

export function usePrediction(ticker: string, horizon = 5) {
  const [data, setData] = useState<PredictionResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    if (!ticker) return;

    setLoading(true);
    setError(null);

    predictionApi
      .predict(ticker, horizon)
      .then((res) => {
        if (mounted) {
          setData(res);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (mounted) {
          setError(err.message || "Failed to fetch prediction");
          setLoading(false);
        }
      });

    return () => {
      mounted = false;
    };
  }, [ticker, horizon]);

  return { data, loading, error };
}

export default usePrediction;
