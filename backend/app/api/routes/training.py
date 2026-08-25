from typing import Dict, Any
from fastapi import APIRouter, HTTPException, status
from app.services.model_service import model_service
from app.core.logging import logger

router = APIRouter()

@router.get("/model/info", summary="Get currently active ML model details and metadata")
def get_model_info() -> Dict[str, Any]:
    try:
        meta = model_service.get_metadata()
        return {
            "status": "loaded" if model_service.is_loaded else "uninitialized",
            "metadata": meta,
            "features": model_service.features,
            "features_count": len(model_service.features)
        }
    except Exception as e:
        logger.error(f"Error fetching model info: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
