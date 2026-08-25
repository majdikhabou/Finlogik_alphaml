import math
from typing import Dict, Any, Optional
from app.core.config import settings

class RiskService:
    @staticmethod
    def calculate_risk_management(
        current_price: float,
        prediction: str,
        atr: float,
        volatility: float = 0.0
    ) -> Dict[str, Optional[float]]:
        """
        Calculates Take Profit, Stop Loss, and Risk/Reward ratio based on current price,
        prediction trend (Hausse/Baisse/Stabilité), and Average True Range (ATR).
        """
        if current_price <= 0:
            return {"take_profit": None, "stop_loss": None, "risk_reward": None}
            
        safe_atr = atr if (atr and not math.isnan(atr) and atr > 0) else (current_price * 0.02)
        
        atr_sl_mult = settings.STOP_LOSS_ATR_MULTIPLIER
        atr_tp_mult = settings.TAKE_PROFIT_ATR_MULTIPLIER
        
        if prediction == "Hausse":
            stop_loss = round(current_price - (safe_atr * atr_sl_mult), 2)
            take_profit = round(current_price + (safe_atr * atr_tp_mult), 2)
            risk = current_price - stop_loss
            reward = take_profit - current_price
        elif prediction == "Baisse":
            stop_loss = round(current_price + (safe_atr * atr_sl_mult), 2)
            take_profit = round(current_price - (safe_atr * atr_tp_mult), 2)
            risk = stop_loss - current_price
            reward = current_price - take_profit
        else: # Stabilité
            stop_loss = round(current_price - (safe_atr * 1.5), 2)
            take_profit = round(current_price + (safe_atr * 1.5), 2)
            risk = current_price - stop_loss
            reward = take_profit - current_price
            
        risk_reward = round(reward / risk, 2) if (risk and risk > 0) else 1.5
        
        return {
            "take_profit": take_profit,
            "stop_loss": stop_loss,
            "risk_reward": risk_reward
        }
