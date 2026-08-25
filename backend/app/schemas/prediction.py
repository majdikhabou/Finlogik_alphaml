from typing import Optional, List
from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    ticker: str = Field(..., example="AAPL")
    horizon: int = Field(5, ge=1, le=30, example=5)

class RiskManagement(BaseModel):
    take_profit: Optional[float] = None
    stop_loss: Optional[float] = None
    risk_reward: Optional[float] = None

class ProbabilitiesSchema(BaseModel):
    BUY: float = 0.33
    HOLD: float = 0.34
    SELL: float = 0.33
    baisse: Optional[float] = 0.33
    stabilite: Optional[float] = 0.34
    hausse: Optional[float] = 0.33

class ModelInfoSchema(BaseModel):
    name: str = "XGBoost Classifier"
    version: str = "3.0.0"

class PredictionResponse(BaseModel):
    ticker: str
    prediction: str  # "Hausse", "Stabilité", "Baisse"
    signal: str      # "BUY", "HOLD", "SELL"
    prediction_class: Optional[int] = 1
    confidence: float
    probabilities: Optional[ProbabilitiesSchema] = None
    model: Optional[ModelInfoSchema] = None
    current_price: float
    predicted_price: float
    variation_percent: float
    horizon_days: int
    timestamp: str
    risk_management: RiskManagement
    rsi: Optional[float] = 50.0
    day_change_pct: Optional[float] = 0.0
    quarter_change_pct: Optional[float] = 0.0
    volatility: Optional[float] = 18.5

class BatchPredictionRequest(BaseModel):
    tickers: List[str] = Field(..., example=["AAPL", "MSFT", "NVDA", "AMZN"])
    horizon: int = Field(5, ge=1, le=30, example=5)

class BatchPredictionResponse(BaseModel):
    predictions: List[PredictionResponse]


class ForecastPointSchema(BaseModel):
    day: str
    price: float
    upper: float
    lower: float
    changePct: float

class ModelTrainingRequest(BaseModel):
    tickers: List[str] = Field(default_factory=lambda: ["AAPL", "MSFT", "NVDA", "TSLA", "GOOGL", "AMZN"])
    period: str = Field("2y", example="2y")
    algorithm: str = Field("xgboost", example="xgboost")
    horizon_days: int = Field(5, ge=1, le=30)
    threshold_percent: float = Field(1.5, example=1.5)
    test_size: float = Field(0.2, example=0.2)

class FeatureImportanceItem(BaseModel):
    feature: str
    importance: float

class ConfusionMatrixItem(BaseModel):
    actual: str
    predicted: str
    count: int

class ModelTrainingResponse(BaseModel):
    status: str
    algorithm: str
    accuracy: float
    f1_score: float
    precision: float
    recall: float
    train_samples: int
    test_samples: int
    horizon_days: int
    training_date: str
    feature_importances: List[FeatureImportanceItem]
    confusion_matrix: List[ConfusionMatrixItem]
    features_used: List[str]

class ModelComparisonItem(BaseModel):
    algorithm: str
    algorithm_name: str
    accuracy: float
    f1_score: float
    precision: float
    recall: float
    execution_time_sec: float

class AlgorithmComparisonResponse(BaseModel):
    tickers: List[str]
    period: str
    horizon_days: int
    results: List[ModelComparisonItem]

class BacktestRequest(BaseModel):
    ticker: str = Field("AAPL")
    period: str = Field("1y")
    initial_balance: float = Field(10000.0)
    horizon_days: int = Field(5)

class BacktestPoint(BaseModel):
    date: str
    price: float
    signal: str
    portfolio_value: float
    benchmark_value: float

class BacktestResponse(BaseModel):
    ticker: str
    period: str
    initial_balance: float
    final_portfolio_value: float
    total_return_percent: float
    benchmark_return_percent: float
    win_rate_percent: float
    total_trades: int
    sharpe_ratio: float
    max_drawdown_percent: float
    history: List[BacktestPoint]

