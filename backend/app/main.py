from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logging import logger
from app.core.database import engine, Base, init_db
import app.models  # Ensure all SQLAlchemy models are registered
from app.services.model_service import model_service

from app.api.routes import health, auth, users, stocks, predictions, comparison, sectors, training, history, dashboard

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load ML Model ONCE and Create DB Tables if missing
    logger.info("Initializing application startup sequence...")
    try:
        init_db()
        logger.info("Database tables & initial seeding initialized successfully.")
    except Exception as e:
        logger.error(f"Error initializing database tables: {e}")

    try:
        model_service.load_model()
        logger.info("ML Model successfully loaded into memory.")
    except Exception as e:
        logger.error(f"Error loading ML model at startup: {e}")
    yield
    # Shutdown
    logger.info("Shutting down application...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    docs_url=f"{settings.API_PREFIX}/docs",
    redoc_url=f"{settings.API_PREFIX}/redoc",
    lifespan=lifespan
)

# CORS Configuration
origins = settings.CORS_ORIGINS
if isinstance(origins, str):
    origins = [origins]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "status": "error",
            "message": "An internal server error occurred. Please try again later.",
            "detail": str(exc) if not isinstance(exc, RuntimeError) else "AI model configuration is invalid"
        }
    )

# Include API Routers
prefix = settings.API_PREFIX
app.include_router(health.router, prefix=prefix, tags=["Health"])
app.include_router(auth.router, prefix=prefix, tags=["Auth"])
app.include_router(users.router, prefix=prefix, tags=["Users"])
app.include_router(dashboard.router, prefix=prefix, tags=["Dashboard"])
app.include_router(stocks.router, prefix=prefix, tags=["Stocks"])
app.include_router(predictions.router, prefix=prefix, tags=["Predictions"])
app.include_router(comparison.router, prefix=prefix, tags=["Comparison"])
app.include_router(sectors.router, prefix=prefix, tags=["Sectors"])
app.include_router(training.router, prefix=prefix, tags=["AI Model Training & Backtesting"])
app.include_router(history.router, prefix=prefix, tags=["History"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
