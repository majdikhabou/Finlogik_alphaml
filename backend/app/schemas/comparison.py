from typing import List, Optional
from pydantic import BaseModel, Field

class ComparisonRequest(BaseModel):
    tickers: List[str] = Field(..., example=["AAPL", "MSFT", "TSLA"])
    days: int = Field(30, ge=5, le=365)

class ComparisonItem(BaseModel):
    ticker: str
    signal: str
    confidence: float
    current_price: float
    prediction: str
    day_change: Optional[float] = 0.0

class ComparisonResponse(BaseModel):
    results: List[ComparisonItem]
