from fastapi import APIRouter
from app.core.config import settings
from app.services.model_service import model_service

router = APIRouter()

@router.get("/health", summary="API Health Check")
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION
    }

@router.get("/health/model", summary="Model Health Check")
def model_health_check():
    is_loaded = model_service.is_loaded
    return {
        "status": "healthy" if is_loaded else "unhealthy",
        "model_loaded": is_loaded,
        "features_count": len(model_service.features),
        "metadata": model_service.metadata
    }
