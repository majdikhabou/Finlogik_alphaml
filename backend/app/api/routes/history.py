from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.services.history_service import history_service

router = APIRouter(prefix="", tags=["History"])

@router.get("/history", summary="Obtenir l'historique personnel de l'utilisateur connecté")
def get_history(
    filter_type: Optional[str] = Query("all", description="Filter type: 'all', 'predictions', or 'comparisons'"),
    ticker: Optional[str] = Query(None, description="Filter by ticker (symbol)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    return history_service.get_user_history(
        db=db,
        user_id=current_user.id,
        filter_type=filter_type,
        ticker=ticker,
        limit=limit,
        offset=offset
    )

@router.get("/history/predictions", summary="Obtenir uniquement les prédictions de l'utilisateur connecté")
def get_predictions_history(
    ticker: Optional[str] = Query(None, description="Filter by ticker (symbol)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    return history_service.get_user_history(
        db=db,
        user_id=current_user.id,
        filter_type="predictions",
        ticker=ticker,
        limit=limit,
        offset=offset
    )

@router.get("/history/comparisons", summary="Obtenir uniquement les comparaisons de l'utilisateur connecté")
def get_comparisons_history(
    ticker: Optional[str] = Query(None, description="Filter by ticker (symbol)"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    return history_service.get_user_history(
        db=db,
        user_id=current_user.id,
        filter_type="comparisons",
        ticker=ticker,
        limit=limit,
        offset=offset
    )
