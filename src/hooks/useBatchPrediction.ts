import { useState, useEffect } from "react";
import type { PredictionResponse } from "../types";
import { predictionApi } from "../api/predictionApi";

export function useBatchPrediction(tickers: string[], horizon = 5) {
  const [predictions, setPredictions] = useState<PredictionResponse[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    if (!tickers || tickers.length === 0) {
      setPredictions([]);
      setLoading(false);
      return;
    }

    setLoading(true);
    setError(null);

    predictionApi
      .predictBatch(tickers, horizon)
      .then((res) => {
        if (mounted) {
          setPredictions(res.predictions || []);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (mounted) {
          setError(err.message || "Failed to fetch batch predictions");
          setLoading(false);
        }
      });

    return () => {
      mounted = false;
    };
  }, [tickers.join(","), horizon]);

  return { predictions, loading, error };
}

export default useBatchPrediction;
