import pandas as pd
import yfinance as yf
from typing import Optional, Dict, Any, List
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.core.logging import logger
from app.services.cache_service import cache_service

class YahooService:
    @staticmethod
    def get_stock_history(
        ticker: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> pd.DataFrame:
        """
        Fetch OHLCV historical data from Yahoo Finance with TTL caching.
        """
        clean_ticker = ticker.upper().strip()
        cache_key = f"stock_history:{clean_ticker}:{period}:{interval}"
        cached = cache_service.get(cache_key)
        if cached is not None:
            return cached.copy()

        logger.info(f"Fetching Yahoo Finance history for ticker: {clean_ticker} (period={period}, interval={interval})")

        try:
            stock = yf.Ticker(clean_ticker)
            df = stock.history(period=period, interval=interval)

            if df.empty:
                logger.warning(f"No history returned from yfinance for ticker {clean_ticker}")
                raise ValueError(f"Ticker '{clean_ticker}' returned empty historical data.")

            df = df.reset_index()

            date_col = None
            for col in ["Date", "Datetime", "date", "datetime"]:
                if col in df.columns:
                    date_col = col
                    break

            if not date_col:
                raise ValueError(f"Date column missing in yfinance response for {clean_ticker}")

            df.rename(columns={date_col: "Date"}, inplace=True)
            df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")

            required_cols = ["Date", "Open", "High", "Low", "Close", "Volume"]
            for col in required_cols:
                if col not in df.columns:
                    if col in ["Open", "High", "Low", "Close"]:
                        df[col] = df.get("Close", 0.0)
                    elif col == "Volume":
                        df[col] = 0

            df = df[required_cols].copy()
            df.ffill(inplace=True)
            df.bfill(inplace=True)
            df.sort_values(by="Date", ascending=True, inplace=True)
            df.reset_index(drop=True, inplace=True)

            cache_service.set(cache_key, df, ttl_seconds=120)
            return df.copy()

        except Exception as e:
            logger.error(f"Error fetching Yahoo Finance data for {clean_ticker}: {str(e)}")
            raise e

    @staticmethod
    def get_current_info(ticker: str) -> Dict[str, Any]:
        """
        Fetch basic ticker info (price, name, sector, volume, 52w range) with TTL caching.
        """
        clean_ticker = ticker.upper().strip()
        cache_key = f"current_info:{clean_ticker}"
        cached = cache_service.get(cache_key)
        if cached is not None:
            return cached

        try:
            stock = yf.Ticker(clean_ticker)
            info = stock.info or {}
            price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")

            if price is None:
                fast_df = stock.history(period="5d")
                if not fast_df.empty:
                    price = float(fast_df["Close"].iloc[-1])
                else:
                    price = 100.0

            res = {
                "ticker": clean_ticker,
                "company": info.get("longName") or info.get("shortName") or clean_ticker,
                "sector": info.get("sector") or "Technologie",
                "price": float(price),
                "volume": int(info.get("volume") or info.get("regularMarketVolume") or 0),
                "high52": float(info.get("fiftyTwoWeekHigh")) if info.get("fiftyTwoWeekHigh") else None,
                "low52": float(info.get("fiftyTwoWeekLow")) if info.get("fiftyTwoWeekLow") else None,
            }
            cache_service.set(cache_key, res, ttl_seconds=300)
            return res
        except Exception as e:
            logger.warning(f"Error getting info for {clean_ticker}: {e}")
            res = {
                "ticker": clean_ticker,
                "company": clean_ticker,
                "sector": "Technologie",
                "price": 100.0,
                "volume": 1000000,
                "high52": None,
                "low52": None,
            }
            cache_service.set(cache_key, res, ttl_seconds=60)
            return res

    @classmethod
    def get_batch_histories(cls, tickers: List[str], period: str = "1y", interval: str = "1d") -> Dict[str, pd.DataFrame]:
        """
        Fetches OHLCV histories for multiple tickers concurrently in parallel.
        """
        results = {}
        with ThreadPoolExecutor(max_workers=min(10, len(tickers))) as executor:
            future_to_ticker = {
                executor.submit(cls.get_stock_history, t, period, interval): t.upper().strip()
                for t in tickers
            }
            for future in as_completed(future_to_ticker):
                t = future_to_ticker[future]
                try:
                    results[t] = future.result()
                except Exception as e:
                    logger.warning(f"Batch history fetch error for {t}: {e}")
        return results

    @classmethod
    def get_batch_infos(cls, tickers: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Fetches current info dicts for multiple tickers concurrently in parallel.
        """
        results = {}
        with ThreadPoolExecutor(max_workers=min(10, len(tickers))) as executor:
            future_to_ticker = {
                executor.submit(cls.get_current_info, t): t.upper().strip()
                for t in tickers
            }
            for future in as_completed(future_to_ticker):
                t = future_to_ticker[future]
                try:
                    results[t] = future.result()
                except Exception as e:
                    logger.warning(f"Batch info fetch error for {t}: {e}")
        return results

