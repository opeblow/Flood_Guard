import httpx
from typing import Optional
from datetime import datetime
import asyncio
from loguru import logger
from app.core.config import get_settings
from app.schemas.flood import WeatherData, LocationInput
from app.core.logging import setup_logging


setup_logging("INFO")


class WeatherService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.base_url = self.settings.open_meteo_base_url
        self._client: Optional[httpx.AsyncClient] = None
    
    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=30.0)
        return self._client
    
    async def close(self) -> None:
        if self._client and not self._client.is_closed:
            await self._client.aclose()
    
    async def fetch_current_weather(self, location: LocationInput) -> WeatherData:
        logger.info(f"Fetching weather data for location: {location.latitude}, {location.longitude}")
        
        try:
            client = await self._get_client()
            
            params = {
                "latitude": location.latitude,
                "longitude": location.longitude,
                "current": "temperature_2m,relative_humidity_2m,rain",
                "timezone": "auto",
            }
            
            response = await client.get(f"{self.base_url}/forecast", params=params)
            response.raise_for_status()
            
            data = response.json()
            
            weather = WeatherData(
                latitude=location.latitude,
                longitude=location.longitude,
                temperature=float(data["current"]["temperature_2m"]),
                humidity=float(data["current"]["relative_humidity_2m"]),
                rainfall=float(data["current"]["rain"]),
                timestamp=datetime.fromisoformat(data["current"]["time"])
            )
            
            logger.info(f"Weather data fetched: temp={weather.temperature}°C, humidity={weather.humidity}%, rainfall={weather.rainfall}mm")
            
            return weather
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching weather data: {e.response.status_code}")
            raise WeatherAPIError(f"Failed to fetch weather data: {e.response.status_code}")
        except httpx.TimeoutException:
            logger.error("Timeout fetching weather data from Open-Meteo API")
            raise WeatherAPIError("Weather API request timed out")
        except Exception as e:
            logger.error(f"Unexpected error fetching weather data: {str(e)}")
            raise WeatherAPIError(f"Failed to fetch weather data: {str(e)}")
    
    async def get_weather_with_fallback(self, location: LocationInput) -> WeatherData:
        try:
            return await self.fetch_current_weather(location)
        except WeatherAPIError:
            logger.warning("Primary API failed, using fallback values")
            return self._get_default_weather(location)
    
    def _get_default_weather(self, location: LocationInput) -> WeatherData:
        return WeatherData(
            latitude=location.latitude,
            longitude=location.longitude,
            temperature=20.0,
            humidity=65.0,
            rainfall=0.0,
            timestamp=datetime.utcnow()
        )


class WeatherAPIError(Exception):
    pass


weather_service = WeatherService()
