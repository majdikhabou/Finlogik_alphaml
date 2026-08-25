import pytest
import numpy as np
from unittest.mock import patch
import pandas as pd
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_get_model_info():
    response = client.get("/api/model/info")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "loaded"
    assert "metadata" in data
    assert "features" in data
    assert data["features_count"] == len(data["features"])
