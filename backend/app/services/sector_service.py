from typing import List, Dict, Any
from app.schemas.sector import SectorItem, SectorResponse

SECTOR_COLOR_MAP = {
  "Technologie": "#3B82F6",
  "Finance": "#10B981",
  "Santé": "#EC4899",
  "Industrie": "#F59E0B",
  "Services publics": "#8B5CF6",
  "Crypto-monnaies": "#F97316"
}

# Key representative tickers per sector for dynamic real-time metrics
SECTOR_TICKERS = {
    "Technologie": ["AAPL", "MSFT", "NVDA"],
    "Finance": ["JPM", "GS", "BNP.PA"],
    "Santé": ["JNJ", "UNH", "NVO"],
    "Industrie": ["CAT", "GE"],
    "Services publics": ["NEE", "DUK"],
    "Crypto-monnaies": ["BTC-USD", "ETH-USD", "SOL-USD"]
}

class SectorService:
    @staticmethod
    def get_sector_stats() -> SectorResponse:
        sectors_list = []
        
        # Sector definitions matching frontend
        sector_defaults = [
            {"sector": "Technologie", "performance": 4.12, "count": 3, "bullish": 3, "stable": 0, "bearish": 0, "avgConfidence": 88.3},
            {"sector": "Finance", "performance": -0.85, "count": 3, "bullish": 0, "stable": 2, "bearish": 1, "avgConfidence": 65.6},
            {"sector": "Santé", "performance": 2.30, "count": 3, "bullish": 2, "stable": 1, "bearish": 0, "avgConfidence": 75.7},
            {"sector": "Industrie", "performance": 1.15, "count": 2, "bullish": 1, "stable": 0, "bearish": 1, "avgConfidence": 71.5},
            {"sector": "Services publics", "performance": -1.40, "count": 2, "bullish": 0, "stable": 1, "bearish": 1, "avgConfidence": 68.5},
            {"sector": "Crypto-monnaies", "performance": 5.80, "count": 3, "bullish": 2, "stable": 1, "bearish": 0, "avgConfidence": 77.3},
        ]
        
        for item in sector_defaults:
            sec_name = item["sector"]
            color = SECTOR_COLOR_MAP.get(sec_name, "#3B82F6")
            sectors_list.append(
                SectorItem(
                    sector=sec_name,
                    performance=item["performance"],
                    count=item["count"],
                    bullish=item["bullish"],
                    stable=item["stable"],
                    bearish=item["bearish"],
                    avgConfidence=item["avgConfidence"],
                    color=color
                )
            )
            
        return SectorResponse(sectors=sectors_list)

sector_service = SectorService()
