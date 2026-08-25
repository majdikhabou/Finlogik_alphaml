import time
import pytest
from unittest.mock import patch
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app
from app.services.cache_service import cache_service

client = TestClient(app)

def test_performance_model_info():
    t0 = time.time()
    response = client.get("/api/model/info")
    dur = time.time() - t0
    assert response.status_code == 200
    print(f"\n[PERFORMANCE TEST] GET /api/model/info duration: {dur*1000:.2f} ms")
    assert dur < 0.500

@patch("app.services.yahoo_service.YahooService.get_current_info")
@patch("app.services.yahoo_service.YahooService.get_stock_history")
def test_performance_stocks_cache(mock_history, mock_info):
    dates = pd.date_range("2024-01-01", periods=60)
    mock_df = pd.DataFrame({
        "Date": dates,
        "Open": [150.0 + i for i in range(60)],
        "High": [155.0 + i for i in range(60)],
        "Low": [149.0 + i for i in range(60)],
        "Close": [152.0 + i for i in range(60)],
        "Volume": [50000 + i*100 for i in range(60)]
    })
    mock_history.return_value = mock_df
    mock_info.return_value = {
        "ticker": "AAPL", "company": "Apple Inc.", "sector": "Technologie",
        "price": 150.0, "volume": 1000000, "high52": 180.0, "low52": 130.0
    }

    cache_service.clear()
    t0 = time.time()
    resp1 = client.get("/api/stocks")
    dur1 = time.time() - t0
    assert resp1.status_code == 200

    t1 = time.time()
    resp2 = client.get("/api/stocks")
    dur2 = time.time() - t1
    assert resp2.status_code == 200

    print(f"\n[PERFORMANCE TEST] GET /api/stocks First Call: {dur1*1000:.2f} ms | Cache Hit: {dur2*1000:.2f} ms")
    assert dur2 < 0.050

@patch("app.services.yahoo_service.yf.Ticker")
def test_performance_comparison_cache(mock_ticker):
    from app.core.database import init_db
    init_db()
    email = "testperf_user@alphaml.com"
    client.post("/api/auth/register", json={"username": "testperf", "email": email, "password": "password123"})
    res = client.post("/api/auth/login", json={"email": email, "password": "password123"})
    token = res.json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}

    dates = pd.date_range("2024-01-01", periods=60)
    mock_df = pd.DataFrame({
        "Date": dates,
        "Open": [150.0 + i for i in range(60)],
        "High": [155.0 + i for i in range(60)],
        "Low": [149.0 + i for i in range(60)],
        "Close": [152.0 + i for i in range(60)],
        "Volume": [50000 + i*100 for i in range(60)]
    })
    mock_ticker.return_value.history.return_value = mock_df

    cache_service.clear()
    t0 = time.time()
    resp1 = client.get("/api/comparison?tickers=AAPL,MSFT,NVDA", headers=headers)
    dur1 = time.time() - t0
    assert resp1.status_code == 200

    t1 = time.time()
    resp2 = client.get("/api/comparison?tickers=AAPL,MSFT,NVDA", headers=headers)
    dur2 = time.time() - t1
    assert resp2.status_code == 200

    print(f"\n[PERFORMANCE TEST] GET /api/comparison First Call: {dur1*1000:.2f} ms | Cache Hit: {dur2*1000:.2f} ms")
    assert dur2 < 0.050
