import time
from typing import List
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.services.prediction_service import prediction_service
from app.services.yahoo_service import YahooService
from app.services.cache_service import cache_service
from app.schemas.comparison import ComparisonItem, ComparisonResponse
from app.core.logging import logger

class ComparisonService:
    @staticmethod
    def _process_single_comparison(ticker: str) -> ComparisonItem:
        clean_ticker = ticker.upper().strip()
        try:
            pred = prediction_service.get_prediction(clean_ticker)
            day_change = getattr(pred, "day_change_pct", pred.variation_percent)

            return ComparisonItem(
                ticker=clean_ticker,
                signal=pred.signal,
                confidence=pred.confidence,
                current_price=pred.current_price,
                prediction=pred.prediction,
                day_change=day_change
            )
        except Exception as e:
            logger.error(f"Error comparing ticker {clean_ticker}: {e}")
            return ComparisonItem(
                ticker=clean_ticker,
                signal="—",
                confidence=0.0,
                current_price=100.0,
                prediction="Indisponible",
                day_change=0.0
            )

    @classmethod
    def compare_tickers(cls, tickers: List[str]) -> ComparisonResponse:
        t0 = time.time()
        clean_tickers = sorted(list(set(t.upper().strip() for t in tickers if t.strip())))
        cache_key = f"comparison:{','.join(clean_tickers)}"
        cached = cache_service.get(cache_key)
        if cached is not None:
            dur = time.time() - t0
            logger.info(f"[PERFORMANCE] endpoint=/api/comparison duration={dur:.4f}s (CACHE HIT)")
            return cached

        results_dict = {}
        with ThreadPoolExecutor(max_workers=min(8, len(clean_tickers))) as executor:
            future_to_ticker = {
                executor.submit(cls._process_single_comparison, t): t
                for t in clean_tickers
            }
            for future in as_completed(future_to_ticker):
                t = future_to_ticker[future]
                try:
                    results_dict[t] = future.result()
                except Exception as e:
                    logger.error(f"Failed processing comparison item for {t}: {e}")

        results = [results_dict[t] for t in clean_tickers if t in results_dict]
        resp = ComparisonResponse(results=results)

        cache_service.set(cache_key, resp, ttl_seconds=60)
        dur = time.time() - t0
        logger.info(f"[PERFORMANCE] endpoint=/api/comparison duration={dur:.4f}s")
        return resp

comparison_service = ComparisonService()

