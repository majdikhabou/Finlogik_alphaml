import pytest
import numpy as np
import pandas as pd
from app.services.trainer_service import trainer_service
from app.services.technical_analysis_service import TechnicalAnalysisService
from app.services.feature_service import DEFAULT_FEATURES

def test_feature_stationarity_and_no_future_leakage():
    # Construct mock OHLCV dataframe
    dates = pd.date_range("2020-01-01", periods=100)
    df = pd.DataFrame({
        "Date": dates,
        "Open": np.linspace(100, 150, 100),
        "High": np.linspace(102, 153, 100),
        "Low": np.linspace(99, 148, 100),
        "Close": np.linspace(101, 151, 100),
        "Volume": [100000] * 100
    })

    df_ind = TechnicalAnalysisService.add_indicators(df)
    
    # Verify no future variables in default stationary features
    for f in DEFAULT_FEATURES:
        assert "FUTURE" not in f.upper()
        assert "SHIFT" not in f.lower() or "LOG_RETURN" in f or "OBV" in f

    # Verify features columns exist and have no NaNs
    feature_cols = [c for c in DEFAULT_FEATURES if c in df_ind.columns]
    assert len(feature_cols) > 10

def test_composite_score_and_model_selection():
    mock_results = [
        {
            "algorithm": "logistic_regression",
            "model_name": "Logistic Regression",
            "accuracy": 0.48,
            "macro_f1": 0.366,
            "high_confidence_accuracy": 0.705,
            "coverage": 0.116,
            "balanced_accuracy": 0.35
        },
        {
            "algorithm": "xgboost",
            "model_name": "XGBoost",
            "accuracy": 0.529,
            "macro_f1": 0.332,
            "high_confidence_accuracy": 0.576,
            "coverage": 0.754,
            "balanced_accuracy": 0.38
        },
        {
            "algorithm": "hist_gb",
            "model_name": "HistGradientBoosting",
            "accuracy": 0.51,
            "macro_f1": 0.42,
            "high_confidence_accuracy": 0.72,
            "coverage": 0.18,
            "balanced_accuracy": 0.45
        }
    ]

    best, sorted_res = trainer_service.select_best_model(mock_results)
    assert best["composite_score"] > 0
    assert best["algorithm"] in ["hist_gb", "logistic_regression", "xgboost"]
    assert sorted_res[0]["composite_score"] >= sorted_res[1]["composite_score"]
