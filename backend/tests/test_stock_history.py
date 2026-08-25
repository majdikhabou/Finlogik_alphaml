import pytest
from unittest.mock import patch
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@patch("app.services.yahoo_service.yf.Ticker")
def test_stock_history_success(mock_ticker):
    from app.services.cache_service import cache_service
    cache_service.clear()
    # Mock DataFrame response from yfinance
    dates = pd.date_range("2026-08-01", periods=5)
    mock_df = pd.DataFrame({
        "Date": dates,
        "Open": [200.0, 201.0, 202.0, 203.0, 204.0],
        "High": [205.0, 206.0, 207.0, 208.0, 209.0],
        "Low": [199.0, 200.0, 201.0, 202.0, 203.0],
        "Close": [202.0, 203.0, 204.0, 205.0, 206.0],
        "Volume": [10000, 12000, 11000, 13000, 14000]
    })
    mock_ticker.return_value.history.return_value = mock_df

    response = client.get("/api/stocks/AAPL/history?period=1y&interval=1d")
    assert response.status_code == 200
    data = response.json()
    assert data["ticker"] == "AAPL"
    assert len(data["data"]) == 5
    assert data["data"][0]["close"] == 202.0

def test_invalid_ticker():
    with patch("app.services.yahoo_service.yf.Ticker") as mock_ticker:
        mock_ticker.return_value.history.return_value = pd.DataFrame()
        response = client.get("/api/stocks/INVALIDTICKER123/history")
        assert response.status_code == 404
