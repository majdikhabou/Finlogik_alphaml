import time
from typing import List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.stock import StockHistoryResponse, StockPricePoint, StockItem
from app.services.yahoo_service import YahooService
from app.services.prediction_service import prediction_service
from app.services.cache_service import cache_service
from app.core.logging import logger

router = APIRouter()

TRACKED_TICKERS = [
    ("AAPL", "Apple Inc.", "Technologie"),
    ("MSFT", "Microsoft Corp.", "Technologie"),
    ("NVDA", "NVIDIA Corp.", "Technologie"),
    ("JPM", "JPMorgan Chase", "Finance"),
    ("GS", "Goldman Sachs", "Finance"),
    ("BNP.PA", "BNP Paribas", "Finance"),
    ("JNJ", "Johnson & Johnson", "Santé"),
    ("UNH", "UnitedHealth Group", "Santé"),
    ("NVO", "Novo Nordisk A/S", "Santé"),
    ("CAT", "Caterpillar Inc.", "Industrie"),
    ("GE", "GE Aerospace", "Industrie"),
    ("NEE", "NextEra Energy", "Services publics"),
    ("DUK", "Duke Energy", "Services publics"),
    ("BTC-USD", "Bitcoin", "Crypto-monnaies"),
    ("ETH-USD", "Ethereum", "Crypto-monnaies"),
    ("SOL-USD", "Solana", "Crypto-monnaies"),
]

@router.get("/stocks/{ticker}/history", response_model=StockHistoryResponse, summary="Get ticker historical OHLCV data")
def get_stock_history(
    ticker: str,
    period: str = Query("1y", description="Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)"),
    interval: str = Query("1d", description="Data interval (1m, 2m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo)")
):
    t0 = time.time()
    try:
        df = YahooService.get_stock_history(ticker, period=period, interval=interval)
        data_points = [
            StockPricePoint(
                date=str(row["Date"]),
                open=float(row["Open"]),
                high=float(row["High"]),
                low=float(row["Low"]),
                close=float(row["Close"]),
                volume=int(row["Volume"])
            )
            for _, row in df.iterrows()
        ]
        res = StockHistoryResponse(
            ticker=ticker.upper(),
            period=period,
            interval=interval,
            data=data_points
        )
        dur = time.time() - t0
        logger.info(f"[PERFORMANCE] endpoint=/api/stocks/{ticker}/history duration={dur:.4f}s")
        return res
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))
    except Exception as e:
        logger.error(f"Error in GET /stocks/{ticker}/history: {e}")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Yahoo Finance service error: {str(e)}")

def _fetch_single_stock_item(ticker: str, company: str, sector: str) -> StockItem:
    clean_id = ticker.lower().replace("-", "").replace(".", "")
    try:
        pred = prediction_service.get_prediction(ticker)
        info = YahooService.get_current_info(ticker)

        day_chg = getattr(pred, "day_change_pct", pred.variation_percent)
        qtr_chg = getattr(pred, "quarter_change_pct", round(day_chg * 2.5, 2))
        rsi_val = getattr(pred, "rsi", 50.0)
        vol_val = getattr(pred, "volatility", 18.5)

        return StockItem(
            id=clean_id,
            ticker=ticker,
            company=company,
            sector=sector,
            price=pred.current_price,
            dayChange=day_chg,
            quarterChange=qtr_chg,
            rsi=rsi_val,
            prediction=pred.prediction,
            confidence=round(pred.confidence if pred.confidence >= 1.0 else pred.confidence * 100.0, 1),
            isFavorite=ticker in ["AAPL", "NVDA", "NVO"],
            seed=len(clean_id),
            volatility=vol_val,
            high52=info.get("high52"),
            low52=info.get("low52"),
            volume=info.get("volume")
        )
    except Exception as e:
        logger.warning(f"Error building stock item for {ticker}: {e}")
        return StockItem(
            id=clean_id,
            ticker=ticker,
            company=company,
            sector=sector,
            price=150.0,
            dayChange=0.0,
            quarterChange=0.0,
            rsi=50.0,
            prediction="Indisponible",
            confidence=0.0,
            isFavorite=False,
            seed=1
        )

@router.get("/stocks", response_model=List[StockItem], summary="Get list of tracked stocks with live metrics and signals")
def get_all_stocks():
    t0 = time.time()
    cache_key = "stocks:all"
    cached = cache_service.get(cache_key)
    if cached is not None:
        dur = time.time() - t0
        logger.info(f"[PERFORMANCE] endpoint=/api/stocks duration={dur:.4f}s (CACHE HIT)")
        return cached

    stocks_dict = {}
    with ThreadPoolExecutor(max_workers=min(10, len(TRACKED_TICKERS))) as executor:
        future_to_ticker = {
            executor.submit(_fetch_single_stock_item, ticker, company, sector): ticker
            for ticker, company, sector in TRACKED_TICKERS
        }
        for future in as_completed(future_to_ticker):
            t = future_to_ticker[future]
            try:
                stocks_dict[t] = future.result()
            except Exception as e:
                logger.error(f"Error processing stock item {t}: {e}")

    # Preserve original ordering
    stocks_list = [stocks_dict[ticker] for ticker, _, _ in TRACKED_TICKERS if ticker in stocks_dict]

    cache_service.set(cache_key, stocks_list, ttl_seconds=60)
    dur = time.time() - t0
    logger.info(f"[PERFORMANCE] endpoint=/api/stocks duration={dur:.4f}s")
    return stocks_list

@router.get("/stocks/{ticker}", response_model=StockItem, summary="Get single stock detailed metrics")
def get_stock_by_ticker(ticker: str):
    t0 = time.time()
    clean_ticker = ticker.upper()
    cache_key = f"stocks:item:{clean_ticker}"
    cached = cache_service.get(cache_key)
    if cached is not None:
        dur = time.time() - t0
        logger.info(f"[PERFORMANCE] endpoint=/api/stocks/{ticker} duration={dur:.4f}s (CACHE HIT)")
        return cached

    # Find company/sector from TRACKED_TICKERS if exists
    company, sector = clean_ticker, "Technologie"
    for t, c, s in TRACKED_TICKERS:
        if t.upper() == clean_ticker:
            company, sector = c, s
            break

    item = _fetch_single_stock_item(clean_ticker, company, sector)
    cache_service.set(cache_key, item, ttl_seconds=60)
    dur = time.time() - t0
    logger.info(f"[PERFORMANCE] endpoint=/api/stocks/{ticker} duration={dur:.4f}s")
    return item

