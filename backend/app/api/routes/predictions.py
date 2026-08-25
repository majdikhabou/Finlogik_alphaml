from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user, get_current_user_optional
from app.models.user import User
from app.schemas.prediction import (
    PredictionRequest, PredictionResponse, ForecastPointSchema,
    BatchPredictionRequest, BatchPredictionResponse
)
from app.services.prediction_service import prediction_service
from app.services.history_service import history_service
from app.core.logging import logger

router = APIRouter()

@router.post("/predictions", response_model=PredictionResponse, summary="Générer une prédiction ML et la sauvegarder en BDD si connecté")
def create_prediction(
    request: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    try:
        res = prediction_service.get_prediction(request.ticker, horizon_days=request.horizon)
        if current_user:
            try:
                history_service.log_prediction_db(
                    db=db,
                    user_id=current_user.id,
                    ticker=res.ticker,
                    current_price=res.current_price,
                    predicted_price=res.predicted_price,
                    signal=res.signal,
                    confidence=res.confidence,
                    horizon_days=res.horizon_days,
                    model_name=res.model.name if res.model else "XGBoost Classifier"
                )
            except Exception as log_err:
                logger.warning(f"DB prediction history logging failed: {log_err}")
        return res
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))
    except Exception as e:
        logger.error(f"Error in POST /predictions for {request.ticker}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Prediction error: {str(e)}")


@router.post("/predictions/batch", response_model=BatchPredictionResponse, summary="Générer des prédictions groupées")
def create_batch_predictions(
    request: BatchPredictionRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    try:
        preds = prediction_service.get_batch_predictions(request.tickers, horizon_days=request.horizon)
        if current_user:
            for p in preds:
                try:
                    history_service.log_prediction_db(
                        db=db,
                        user_id=current_user.id,
                        ticker=p.ticker,
                        current_price=p.current_price,
                        predicted_price=p.predicted_price,
                        signal=p.signal,
                        confidence=p.confidence,
                        horizon_days=p.horizon_days,
                        model_name=p.model.name if p.model else "XGBoost Classifier"
                    )
                except Exception as log_err:
                    logger.warning(f"DB batch prediction logging failed for {p.ticker}: {log_err}")
        return BatchPredictionResponse(predictions=preds)
    except Exception as e:
        logger.error(f"Error in POST /predictions/batch: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Batch prediction error: {str(e)}")

@router.get("/predictions/{ticker}", response_model=List[ForecastPointSchema], summary="Obtenir les points de prévision jour par jour")
def get_prediction_forecast(
    ticker: str,
    horizon: int = Query(5, ge=1, le=30, description="Forecast horizon in days")
):
    try:
        return prediction_service.get_forecast_points(ticker, num_days=horizon)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))
    except Exception as e:
        logger.error(f"Error in GET /predictions/{ticker}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Forecast error: {str(e)}")
