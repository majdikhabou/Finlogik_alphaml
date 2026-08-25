from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.core.database import Base

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    ticker = Column(String(20), nullable=False, index=True)
    prediction = Column(String(20), nullable=False)  # BUY / HOLD / SELL or Hausse / Baisse / Stabilité
    confidence = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    horizon = Column(Integer, nullable=False, default=5)
    model_name = Column(String(50), nullable=False, default="LightGBM")
    prediction_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="predictions")

    __table_args__ = (
        Index("idx_predictions_user_created", "user_id", "created_at"),
    )
