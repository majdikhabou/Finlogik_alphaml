from typing import List, Optional
from pydantic import BaseModel

class SectorItem(BaseModel):
    sector: str
    performance: float
    count: int
    bullish: int
    stable: int
    bearish: int
    avgConfidence: Optional[float] = 0.0
    color: Optional[str] = "#3B82F6"

class SectorResponse(BaseModel):
    sectors: List[SectorItem]
