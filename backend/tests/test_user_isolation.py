import pytest
from unittest.mock import patch
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import init_db

init_db()
client = TestClient(app)

@patch("app.services.yahoo_service.yf.Ticker")
def test_user_history_isolation(mock_ticker):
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

    user_a_email = "usera_iso@alphaml.com"
    client.post("/api/auth/register", json={"username": "usera_iso", "email": user_a_email, "password": "passwordA"})
    token_a = client.post("/api/auth/login", json={"email": user_a_email, "password": "passwordA"}).json()["access_token"]

    user_b_email = "userb_iso@alphaml.com"
    client.post("/api/auth/register", json={"username": "userb_iso", "email": user_b_email, "password": "passwordB"})
    token_b = client.post("/api/auth/login", json={"email": user_b_email, "password": "passwordB"}).json()["access_token"]

    # User A generates prediction for AAPL
    pred_a = client.post("/api/predictions", json={"ticker": "AAPL", "horizon": 5}, headers={"Authorization": f"Bearer {token_a}"})
    assert pred_a.status_code == 200

    # User B generates prediction for MSFT
    pred_b = client.post("/api/predictions", json={"ticker": "MSFT", "horizon": 5}, headers={"Authorization": f"Bearer {token_b}"})
    assert pred_b.status_code == 200

    # User A checks history -> sees AAPL, not MSFT
    history_a = client.get("/api/history", headers={"Authorization": f"Bearer {token_a}"}).json()
    tickers_a = [h.get("ticker") for h in history_a if h.get("type") == "prediction"]
    assert "AAPL" in tickers_a
    assert "MSFT" not in tickers_a

    # User B checks history -> sees MSFT, not AAPL
    history_b = client.get("/api/history", headers={"Authorization": f"Bearer {token_b}"}).json()
    tickers_b = [h.get("ticker") for h in history_b if h.get("type") == "prediction"]
    assert "MSFT" in tickers_b
    assert "AAPL" not in tickers_b
