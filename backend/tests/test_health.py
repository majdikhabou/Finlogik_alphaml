import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "trading-ai-api"
    assert "version" in data

def test_model_health():
    response = client.get("/api/health/model")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "model_loaded" in data
