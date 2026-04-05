from typing import List, Optional
import numpy as np
import torch
from pathlib import Path
import joblib
from datetime import datetime

from app.core.config import get_settings
from app.schemas.flood import WeatherData, FloodRiskPrediction, FloodRiskLevel
from app.core.logging import setup_logging
from loguru import logger

setup_logging("INFO")


class FloodRiskModel:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model: Optional[torch.nn.Module] = None
        self.scaler: Optional[joblib.load] = None
        self.selected_features: Optional[List[str]] = None
        self._is_loaded: bool = False
    
    def load(self) -> bool:
        try:
            logger.info(f"Loading model from {self.settings.model_path}")
            
            checkpoint = torch.load(
                self.settings.model_path,
                map_location=self.device,
                weights_only=False
            )
            
            from app.models.neural_network import FloodRiskClassifier
            
            config = checkpoint.get("model_config", {})
            self.model = FloodRiskClassifier(
                input_size=config.get("input_size", 5),
                output_size=config.get("output_size", 1)
            ).to(self.device)
            
            self.model.load_state_dict(checkpoint["model_state_dict"])
            self.model.eval()
            
            self.scaler = joblib.load(self.settings.scaler_path)
            self.selected_features = joblib.load(self.settings.features_path)
            
            self._is_loaded = True
            logger.info(f"Model loaded successfully on {self.device}")
            
            return True
            
        except FileNotFoundError as e:
            logger.error(f"Model files not found: {e}")
            return False
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            return False
    
    @property
    def is_loaded(self) -> bool:
        return self._is_loaded
    
    def _prepare_features(self, weather: WeatherData) -> np.ndarray:
        feature_mapping = {
            "Rainfall": weather.rainfall,
            "humidity": weather.humidity,
            "temperature": weather.temperature,
            "elevation_estimate": self._estimate_elevation(weather.latitude),
            "slope_estimate": self._estimate_slope(weather.latitude, weather.longitude),
        }
        
        available_features = []
        for feature in self.selected_features:
            if feature in feature_mapping:
                available_features.append(feature_mapping[feature])
            else:
                available_features.append(0.0)
        
        return np.array(available_features).reshape(1, -1)
    
    def _estimate_elevation(self, latitude: float) -> float:
        return np.abs(latitude) * 50 + 100
    
    def _estimate_slope(self, latitude: float, longitude: float) -> float:
        return np.abs(np.sin(latitude) * np.cos(longitude)) * 10
    
    def predict(self, weather: WeatherData) -> FloodRiskPrediction:
        if not self._is_loaded:
            raise RuntimeError("Model not loaded")
        
        features = self._prepare_features(weather)
        features_scaled = self.scaler.transform(features)
        
        with torch.no_grad():
            X_tensor = torch.FloatTensor(features_scaled).to(self.device)
            output = self.model(X_tensor)
            risk_score = output.cpu().numpy().flatten()[0]
        
        risk_level = self._get_risk_level(risk_score)
        confidence = self._get_confidence(risk_score)
        recommendations = self._get_recommendations(risk_level, weather)
        
        return FloodRiskPrediction(
            risk_level=risk_level,
            risk_score=float(risk_score),
            risk_percentage=float(risk_score * 100),
            location=type("Location", (), {"latitude": weather.latitude, "longitude": weather.longitude})(),
            weather_data=weather,
            model_version=self.settings.app_version,
            prediction_timestamp=datetime.utcnow(),
            confidence=confidence,
            recommendations=recommendations
        )
    
    def _get_risk_level(self, score: float) -> FloodRiskLevel:
        if score < 0.33:
            return FloodRiskLevel.LOW
        elif score < 0.66:
            return FloodRiskLevel.MEDIUM
        else:
            return FloodRiskLevel.HIGH
    
    def _get_confidence(self, score: float) -> str:
        distance_from_half = abs(score - 0.5)
        if distance_from_half < 0.1:
            return "low"
        elif distance_from_half < 0.3:
            return "medium"
        else:
            return "high"
    
    def _get_recommendations(self, risk_level: FloodRiskLevel, weather: WeatherData) -> List[str]:
        recommendations = []
        
        if risk_level == FloodRiskLevel.HIGH:
            recommendations.extend([
                "Evacuate immediately if in a low-lying area",
                "Move to higher ground",
                "Avoid driving through flooded areas",
                "Keep emergency supplies ready",
            ])
        elif risk_level == FloodRiskLevel.MEDIUM:
            recommendations.extend([
                "Monitor local weather updates",
                "Prepare emergency kit",
                "Avoid low-lying areas",
                "Stay informed about evacuation routes",
            ])
        else:
            recommendations.extend([
                "Continue normal activities",
                "Stay aware of weather changes",
                "Keep emergency contact numbers handy",
            ])
        
        if weather.rainfall > 10:
            recommendations.append("Heavy rainfall detected - be cautious of sudden flooding")
        if weather.humidity > 80:
            recommendations.append("High humidity may indicate storm conditions")
        
        return recommendations[:5]


class PredictionServiceError(Exception):
    pass


flood_model = FloodRiskModel()
