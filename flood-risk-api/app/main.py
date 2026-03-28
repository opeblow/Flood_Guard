from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.services.prediction import flood_model
from app.core.config import get_settings
from app.core.logging import setup_logging


settings = get_settings()
setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger = setup_logging("startup")
    logger.info("Starting Flood Risk Prediction API")
    
    model_loaded = flood_model.load()
    if model_loaded:
        logger.info("ML model loaded successfully")
    else:
        logger.warning("ML model not loaded - prediction endpoint may not work")
    
    yield
    
    logger.info("Shutting down Flood Risk Prediction API")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Real-time flood risk prediction using machine learning and weather data",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
