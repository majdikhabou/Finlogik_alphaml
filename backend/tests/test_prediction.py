import pytest
from unittest.mock import patch
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import init_db

init_db()
client = TestClient(app)

def get_auth_header():
    email = "testpred_user@alphaml.com"
    client.post("/api/auth/register", json={"username": "testpred", "email": email, "password": "password123"})
    res = client.post("/api/auth/login", json={"email": email, "password": "password123"})
    token = res.json().get("access_token")
    return {"Authorization": f"Bearer {token}"}

@patch("app.services.yahoo_service.yf.Ticker")
def test_prediction_endpoint(mock_ticker):
    from app.services.cache_service import cache_service
    cache_service.clear()
    dates = pd.date_range("2026-07-01", periods=60)
    mock_df = pd.DataFrame({
        "Date": dates,
        "Open": [150.0 + i for i in range(60)],
        "High": [155.0 + i for i in range(60)],
        "Low": [149.0 + i for i in range(60)],
        "Close": [152.0 + i for i in range(60)],
        "Volume": [50000 + i*100 for i in range(60)]
    })
    mock_ticker.return_value.history.return_value = mock_df

    headers = get_auth_header()
    payload = {"ticker": "AAPL", "horizon": 5}
    response = client.post("/api/predictions", json=payload, headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["ticker"] == "AAPL"
    assert data["signal"] in ["BUY", "HOLD", "SELL"]
    assert data["prediction"] in ["Hausse", "Stabilité", "Baisse"]
    assert "confidence" in data
    assert "probabilities" in data
    assert "BUY" in data["probabilities"]
    assert "HOLD" in data["probabilities"]
    assert "SELL" in data["probabilities"]
    assert "model" in data
    assert "risk_management" in data
    assert data["risk_management"]["take_profit"] is not None
    assert data["risk_management"]["stop_loss"] is not None

@patch("app.services.yahoo_service.yf.Ticker")
def test_batch_predictions_endpoint(mock_ticker):
    from app.services.cache_service import cache_service
    cache_service.clear()
    dates = pd.date_range("2026-07-01", periods=60)
    mock_df = pd.DataFrame({
        "Date": dates,
        "Open": [150.0 + i for i in range(60)],
        "High": [155.0 + i for i in range(60)],
        "Low": [149.0 + i for i in range(60)],
        "Close": [152.0 + i for i in range(60)],
        "Volume": [50000 + i*100 for i in range(60)]
    })
    mock_ticker.return_value.history.return_value = mock_df

    headers = get_auth_header()
    payload = {"tickers": ["AAPL", "MSFT", "NVDA"], "horizon": 5}
    response = client.post("/api/predictions/batch", json=payload, headers=headers)
    
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert len(data["predictions"]) == 3
    for pred in data["predictions"]:
        assert pred["signal"] in ["BUY", "HOLD", "SELL"]
        assert "probabilities" in pred
