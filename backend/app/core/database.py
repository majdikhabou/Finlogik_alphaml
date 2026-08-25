import os
import pymysql
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
from app.core.logging import logger

db_url = settings.DATABASE_URL

def ensure_mysql_db_exists(url: str):
    if not url.startswith("mysql"):
        return
    try:
        parts = url.split("://")[1]
        user_pass_host, dbname = parts.split("/")
        dbname = dbname.split("?")[0]
        
        user_pass, host_port = user_pass_host.split("@")
        user = user_pass.split(":")[0]
        password = user_pass.split(":")[1] if ":" in user_pass else ""
        host = host_port.split(":")[0]
        port = int(host_port.split(":")[1]) if ":" in host_port else 3306

        conn = pymysql.connect(host=host, port=port, user=user, password=password)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{dbname}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.close()
        logger.info(f"MySQL database '{dbname}' verified/created.")
    except Exception as e:
        logger.warning(f"Could not auto-create MySQL database '{dbname}': {e}")

connect_args = {}
if db_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}
else:
    ensure_mysql_db_exists(db_url)

try:
    engine = create_engine(
        db_url,
        pool_pre_ping=True,
        pool_recycle=3600,
        connect_args=connect_args
    )
except Exception as e:
    logger.warning(f"Could not connect to configured database ({db_url}): {e}. Falling back to SQLite.")
    sqlite_url = "sqlite:///./alphaml.db"
    engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def seed_initial_data():
    from app.models.user import User
    from app.models.prediction import Prediction
    from app.models.comparison import Comparison
    from app.core.security import get_password_hash
    from datetime import datetime, timedelta

    db = SessionLocal()
    try:
        # 1. Seed default user if absent
        user = db.query(User).filter(User.username == "mourad").first()
        if not user:
            user = User(
                username="mourad",
                email="mourad@gmail.com",
                password_hash=get_password_hash("password123"),
                created_at=datetime.utcnow()
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            logger.info("Seeded default user 'mourad' into database.")

        # 2. Seed initial predictions if empty
        pred_count = db.query(Prediction).count()
        if pred_count == 0:
            initial_preds = [
                ("AAPL", "Hausse", 84.5, 182.5, 5, "LightGBM Classifier"),
                ("NVDA", "Hausse", 91.2, 875.3, 5, "LightGBM Classifier"),
                ("MSFT", "Hausse", 79.4, 415.2, 5, "LightGBM Classifier"),
                ("JPM", "Baisse", 76.1, 198.7, 5, "LightGBM Classifier"),
                ("GS", "Baisse", 71.3, 452.1, 5, "LightGBM Classifier"),
                ("BNP.PA", "Hausse", 78.0, 61.3, 5, "LightGBM Classifier"),
                ("NVO", "Hausse", 88.6, 128.4, 5, "LightGBM Classifier"),
                ("BTC-USD", "Hausse", 82.4, 67500.0, 5, "LightGBM Classifier"),
                ("ETH-USD", "Baisse", 74.8, 3420.0, 5, "LightGBM Classifier")
            ]
            for idx, (t, p, c, pr, h, m) in enumerate(initial_preds):
                t_stamp = datetime.utcnow() - timedelta(hours=idx * 3)
                db.add(Prediction(
                    user_id=user.id,
                    ticker=t,
                    prediction=p,
                    confidence=c,
                    price=pr,
                    horizon=h,
                    model_name=m,
                    created_at=t_stamp,
                    prediction_date=t_stamp
                ))
            db.commit()
            logger.info("Seeded initial predictions into database.")

        # 3. Seed initial comparison if empty
        comp_count = db.query(Comparison).count()
        if comp_count == 0:
            db.add(Comparison(
                user_id=user.id,
                stocks=["AAPL", "NVDA", "MSFT"],
                comparison_result=[
                    {"ticker": "AAPL", "prediction": "Hausse", "confidence": 84.5, "signal": "BUY"},
                    {"ticker": "NVDA", "prediction": "Hausse", "confidence": 91.2, "signal": "BUY"},
                    {"ticker": "MSFT", "prediction": "Hausse", "confidence": 79.4, "signal": "BUY"}
                ],
                created_at=datetime.utcnow()
            ))
            db.commit()
            logger.info("Seeded initial comparison into database.")
    except Exception as e:
        logger.warning(f"DB auto-seeding warning: {e}")
        db.rollback()
    finally:
        db.close()

def init_db():
    import app.models  # Register all models
    Base.metadata.create_all(bind=engine)
    seed_initial_data()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
