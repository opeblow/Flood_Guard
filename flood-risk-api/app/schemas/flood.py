from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from enum import Enum
from datetime import datetime


class FloodRiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class LocationInput(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")
    
    @field_validator("latitude", "longitude", mode="before")
    @classmethod
    def round_coordinates(cls, v: float) -> float:
        return round(v, 6)


class WeatherData(BaseModel):
    latitude: float
    longitude: float
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100, description="Relative humidity in percentage")
    rainfall: float = Field(..., ge=0, description="Rainfall in mm")
    timestamp: datetime


class FloodRiskPrediction(BaseModel):
    risk_level: FloodRiskLevel
    risk_score: float = Field(..., ge=0, le=1, description="Probability of flood risk")
    risk_percentage: float = Field(..., ge=0, le=100, description="Risk percentage")
    location: LocationInput
    weather_data: WeatherData
    model_version: str
    prediction_timestamp: datetime = Field(default_factory=datetime.utcnow)
    confidence: str = Field(..., description="Model confidence level")
    recommendations: List[str]


class PredictionResponse(BaseModel):
    success: bool
    data: Optional[FloodRiskPrediction] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthCheck(BaseModel):
    status: str
    version: str
    model_loaded: bool
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
