from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.prediction import Prediction
from app.models.comparison import Comparison
from app.core.logging import logger

class HistoryService:
    def log_prediction_db(
        self,
        db: Session,
        user_id: int,
        ticker: str,
        current_price: float,
        predicted_price: float,
        signal: str,
        confidence: float,
        horizon_days: int,
        model_name: str = "LightGBM"
    ) -> Dict[str, Any]:
        pred_label = "Hausse" if signal in ["BUY", "Hausse"] else "Baisse"
        db_item = Prediction(
            user_id=user_id,
            ticker=ticker.upper(),
            prediction=pred_label,
            confidence=confidence,
            price=current_price,
            horizon=horizon_days,
            model_name=model_name,
            prediction_date=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)

        return {
            "id": db_item.id,
            "type": "prediction",
            "timestamp": db_item.created_at.isoformat() + "Z",
            "date": db_item.created_at.strftime("%d/%m/%Y %H:%M"),
            "ticker": db_item.ticker,
            "current_price": db_item.price,
            "predicted_price": predicted_price,
            "signal": signal,
            "confidence": db_item.confidence,
            "horizon_days": db_item.horizon,
            "prediction": db_item.prediction,
            "model_name": db_item.model_name
        }

    def log_comparison_db(
        self,
        db: Session,
        user_id: int,
        tickers: List[str],
        results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        db_item = Comparison(
            user_id=user_id,
            stocks=[t.upper() for t in tickers],
            comparison_result=results,
            created_at=datetime.utcnow()
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)

        summary_items = [
            f"{r.get('ticker')} → {r.get('signal', 'BUY')}"
            for r in results
        ]
        return {
            "id": db_item.id,
            "type": "comparison",
            "timestamp": db_item.created_at.isoformat() + "Z",
            "date": db_item.created_at.strftime("%d/%m/%Y %H:%M"),
            "tickers": db_item.stocks,
            "ticker": " / ".join(db_item.stocks),
            "summary": " | ".join(summary_items),
            "results": results
        }

    def get_user_history(
        self,
        db: Session,
        user_id: Optional[int] = None,
        filter_type: Optional[str] = None,
        ticker: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        results = []
        clean_ticker = ticker.strip().upper() if ticker and ticker.strip() else None

        if not filter_type or filter_type in ["all", "prediction", "predictions"]:
            q_pred = db.query(Prediction)
            if user_id:
                q_pred = q_pred.filter(Prediction.user_id == user_id)
            if clean_ticker:
                q_pred = q_pred.filter(Prediction.ticker.like(f"%{clean_ticker}%"))
            preds = (
                q_pred
                .order_by(Prediction.created_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )
            for p in preds:
                sig = "BUY" if p.prediction == "Hausse" else "SELL"
                conf_val = p.confidence if p.confidence >= 1.0 else round(p.confidence * 100.0, 1)
                results.append({
                    "id": p.id,
                    "type": "prediction",
                    "timestamp": p.created_at.isoformat() + "Z",
                    "date": p.created_at.strftime("%d/%m/%Y %H:%M"),
                    "ticker": p.ticker,
                    "current_price": p.price,
                    "predicted_price": round(p.price * (1 + (0.025 if p.prediction == "Hausse" else -0.025)), 2),
                    "signal": sig,
                    "confidence": conf_val,
                    "horizon_days": p.horizon,
                    "prediction": p.prediction,
                    "model_name": p.model_name
                })

        if not filter_type or filter_type in ["all", "comparison", "comparisons"]:
            q_comp = db.query(Comparison)
            if user_id:
                q_comp = q_comp.filter(Comparison.user_id == user_id)
            comps = (
                q_comp
                .order_by(Comparison.created_at.desc())
                .offset(offset)
                .limit(limit)
                .all()
            )
            for c in comps:
                stocks_list = c.stocks if isinstance(c.stocks, list) else []
                if clean_ticker and not any(clean_ticker in s.upper() for s in stocks_list):
                    continue
                res_list = c.comparison_result if isinstance(c.comparison_result, list) else []
                summary_items = [
                    f"{r.get('ticker')} → {r.get('signal', 'HOLD')}"
                    for r in res_list
                ]
                results.append({
                    "id": c.id,
                    "type": "comparison",
                    "timestamp": c.created_at.isoformat() + "Z",
                    "date": c.created_at.strftime("%d/%m/%Y %H:%M"),
                    "tickers": stocks_list,
                    "ticker": " / ".join(stocks_list),
                    "summary": " | ".join(summary_items),
                    "results": res_list
                })

        # Sort combined results by timestamp descending
        results.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return results[offset:offset + limit]

history_service = HistoryService()
