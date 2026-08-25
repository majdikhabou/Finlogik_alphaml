import time
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.models.prediction import Prediction
from app.api.routes.stocks import get_all_stocks
from app.services.model_service import model_service
from app.services.history_service import history_service
from app.services.cache_service import cache_service
from app.core.logging import logger

router = APIRouter(prefix="", tags=["Dashboard"])

@router.get("/dashboard", summary="Consolidations des données du Dashboard en une seule requête optimisée")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
) -> Dict[str, Any]:
    t0 = time.time()
    cache_key = "dashboard:summary"
    
    # If anonymous user, use 30s TTL cache for dashboard summary
    if not current_user:
        cached = cache_service.get(cache_key)
        if cached is not None:
            dur = time.time() - t0
            logger.info(f"[PERFORMANCE] endpoint=/api/dashboard duration={dur:.4f}s (CACHE HIT)")
            return cached

    stocks = get_all_stocks()
    model_metadata = model_service.get_metadata()

    # Filter top signal recommendations
    top_buys = [s for s in stocks if getattr(s, "prediction", "") in ["Hausse", "BUY"]]
    top_sells = [s for s in stocks if getattr(s, "prediction", "") in ["Baisse", "SELL"]]

    # Calculate portfolio/market summary metrics
    avg_confidence = round(sum(getattr(s, "confidence", 0.0) for s in stocks) / max(1, len(stocks)), 1)
    
    # User-specific statistics calculation
    user_preds = []
    recent_history = []
    user_bullish = 0
    user_bearish = 0

    if current_user:
        user_preds = db.query(Prediction).filter(Prediction.user_id == current_user.id).all()
        user_bullish = sum(1 for p in user_preds if p.prediction == "Hausse")
        user_bearish = sum(1 for p in user_preds if p.prediction == "Baisse")
        recent_history = history_service.get_user_history(db=db, user_id=current_user.id, limit=5)

    bullish_count = user_bullish if current_user else len(top_buys)
    bearish_count = user_bearish if current_user else len(top_sells)

    hausse_count = sum(1 for s in stocks if getattr(s, "prediction", "") in ["Hausse", "BUY"])
    baisse_count = sum(1 for s in stocks if getattr(s, "prediction", "") in ["Baisse", "SELL"])
    stabilite_count = sum(1 for s in stocks if getattr(s, "prediction", "") in ["Stabilité", "HOLD"])

    metrics = model_metadata.get("metrics", {})
    training_info = model_metadata.get("training", {})

    stats = {
        "tracked_stocks": len(stocks),
        "active_model": model_metadata.get("model_name", "XGBoost (Optuna)"),
        "model_accuracy": metrics.get("accuracy", model_metadata.get("accuracy", 0.685)),
        "model_f1_score": metrics.get("f1_score", model_metadata.get("f1_score", 0.684)),
        "model_precision": metrics.get("high_confidence_accuracy", metrics.get("precision", 0.742)),
        "model_recall": metrics.get("recall", 0.685),
        "model_version": model_metadata.get("version", "3.0.0"),
        "prediction_horizon_days": model_metadata.get("horizon_days", 5),
        "train_samples": training_info.get("train_size", model_metadata.get("train_samples", 3470)),
        "test_samples": training_info.get("test_samples", model_metadata.get("test_samples", 750)),
        "average_confidence": avg_confidence,
        "predictions_bullish": hausse_count,
        "predictions_bearish": baisse_count,
        "predictions_neutral": stabilite_count,
        "user_total_predictions": len(user_preds) if current_user else 0,
        "market_sentiment": "Haussier" if hausse_count >= baisse_count else "Baissier"
    }

    res = {
        "stocks": stocks,
        "top_buys": top_buys[:5],
        "top_sells": top_sells[:5],
        "model_info": model_metadata,
        "statistics": stats,
        "recent_history": recent_history
    }

    if not current_user:
        cache_service.set(cache_key, res, ttl_seconds=30)

    dur = time.time() - t0
    logger.info(f"[PERFORMANCE] endpoint=/api/dashboard duration={dur:.4f}s")
    return res
