from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user_optional
from app.models.user import User
from app.schemas.comparison import ComparisonRequest, ComparisonResponse
from app.services.comparison_service import comparison_service
from app.services.history_service import history_service
from app.core.logging import logger

router = APIRouter()

@router.post("/comparison", response_model=ComparisonResponse, summary="Comparer les métriques et signaux ML de plusieurs actions")
def compare_stocks(
    request: ComparisonRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    try:
        res = comparison_service.compare_tickers(request.tickers)
        if current_user and res.results:
            try:
                res_dicts = [item.dict() for item in res.results]
                history_service.log_comparison_db(
                    db=db,
                    user_id=current_user.id,
                    tickers=request.tickers,
                    results=res_dicts
                )
            except Exception as log_err:
                logger.warning(f"DB comparison logging failed: {log_err}")
        return res
    except Exception as e:
        logger.error(f"Error in POST /comparison: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/comparison", response_model=ComparisonResponse, summary="Comparer des actions séparées par des virgules")
def get_comparison(
    tickers: str = Query("AAPL,MSFT,NVDA", description="Comma separated list of tickers"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    ticker_list = [t.strip() for t in tickers.split(",") if t.strip()]
    res = comparison_service.compare_tickers(ticker_list)
    if current_user and res.results:
        try:
            res_dicts = [item.dict() for item in res.results]
            history_service.log_comparison_db(
                db=db,
                user_id=current_user.id,
                tickers=ticker_list,
                results=res_dicts
            )
        except Exception as log_err:
            logger.warning(f"DB comparison logging failed: {log_err}")
    return res
