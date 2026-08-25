from fastapi import APIRouter, HTTPException, status
from app.schemas.sector import SectorResponse
from app.services.sector_service import sector_service
from app.core.logging import logger

router = APIRouter()

@router.get("/sectors", response_model=SectorResponse, summary="Get sector-wide performance and signal breakdown")
def get_sectors():
    try:
        return sector_service.get_sector_stats()
    except Exception as e:
        logger.error(f"Error in GET /sectors: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
