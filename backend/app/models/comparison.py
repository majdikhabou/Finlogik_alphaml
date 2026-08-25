from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Index, JSON, Text
from sqlalchemy.orm import relationship
from app.core.database import Base

class Comparison(Base):
    __tablename__ = "comparisons"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    stocks = Column(JSON, nullable=False)  # List of tickers e.g. ["AAPL", "MSFT"]
    comparison_result = Column(JSON, nullable=False)  # Analysis results JSON
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="comparisons")

    __table_args__ = (
        Index("idx_comparisons_user_created", "user_id", "created_at"),
    )
