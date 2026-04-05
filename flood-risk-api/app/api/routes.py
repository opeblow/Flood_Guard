from fastapi import APIRouter, HTTPException, status
from datetime import datetime
from typing import Annotated

from app.schemas.flood import (
    LocationInput,
    PredictionResponse,
    FloodRiskPrediction,
    HealthCheck,
    ErrorResponse,
)
from app.services.weather import weather_service, WeatherAPIError
from app.services.prediction import flood_model, PredictionServiceError
from app.core.config import get_settings
from app.core.logging import setup_logging
from loguru import logger

setup_logging("INFO")
router = APIRouter()
settings = get_settings()


@router.get("/", tags=["Root"])
async def root() -> dict:
    return {
        "message": "Flood Risk Prediction API",
        "version": settings.app_version,
        "docs": "/docs",
    }


@router.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check() -> HealthCheck:
    return HealthCheck(
        status="healthy",
        version=settings.app_version,
        model_loaded=flood_model.is_loaded,
        timestamp=datetime.utcnow()
    )


@router.get(
    "/predict",
    response_model=PredictionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid coordinates"},
        500: {"model": ErrorResponse, "description": "Prediction failed"},
        503: {"model": ErrorResponse, "description": "Model not loaded"},
    },
    tags=["Prediction"],
)
async def predict_flood_risk(location: Annotated[LocationInput, "Location coordinates"]) -> PredictionResponse:
    logger.info(f"Prediction request received for: {location.latitude}, {location.longitude}")
    
    try:
        if not flood_model.is_loaded:
            logger.error("Model not loaded")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Model not loaded. Please ensure the model file exists."
            )
        
        weather_data = await weather_service.fetch_current_weather(location)
        
        prediction = flood_model.predict(weather_data)
        
        logger.info(f"Prediction successful: {prediction.risk_level.value} ({prediction.risk_percentage:.1f}%)")
        
        return PredictionResponse(
            success=True,
            data=prediction,
            timestamp=datetime.utcnow()
        )
        
    except WeatherAPIError as e:
        logger.error(f"Weather API error: {str(e)}")
        return PredictionResponse(
            success=False,
            error=f"Failed to fetch weather data: {str(e)}",
            timestamp=datetime.utcnow()
        )
    except PredictionServiceError as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error in prediction: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )
    finally:
        await weather_service.close()


@router.post(
    "/predict",
    response_model=PredictionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid coordinates"},
        500: {"model": ErrorResponse, "description": "Prediction failed"},
    },
    tags=["Prediction"],
)
async def predict_flood_risk_post(location: LocationInput) -> PredictionResponse:
    logger.info(f"Prediction POST request received for: {location.latitude}, {location.longitude}")
    
    try:
        if not flood_model.is_loaded:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Model not loaded"
            )
        
        weather_data = await weather_service.fetch_current_weather(location)
        prediction = flood_model.predict(weather_data)
        
        return PredictionResponse(
            success=True,
            data=prediction,
            timestamp=datetime.utcnow()
        )
        
    except WeatherAPIError as e:
        logger.error(f"Weather API error: {str(e)}")
        return PredictionResponse(
            success=False,
            error=f"Failed to fetch weather data: {str(e)}",
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return PredictionResponse(
            success=False,
            error=str(e),
            timestamp=datetime.utcnow()
        )
    finally:
        await weather_service.close()
