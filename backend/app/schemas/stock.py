from typing import List, Optional
from pydantic import BaseModel, Field

class StockPricePoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int

class StockHistoryResponse(BaseModel):
    ticker: str
    period: str
    interval: str
    data: List[StockPricePoint]

class StockItem(BaseModel):
    id: str
    ticker: str
    company: str
    sector: str
    price: float
    dayChange: float
    quarterChange: float
    rsi: float
    prediction: str
    confidence: float
    isFavorite: bool = False
    seed: int = 1
    volatility: Optional[float] = None
    high52: Optional[float] = None
    low52: Optional[float] = None
    volume: Optional[int] = None
