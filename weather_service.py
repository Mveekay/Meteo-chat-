"""
Weather service for fetching weather data from various sources.
Supports OpenWeatherMap API and provides fallback to Meteo Kenya website info.
"""
import logging
import requests
from typing import Optional, Dict, Any
from dataclasses import dataclass
from config import config

logger = logging.getLogger(__name__)


@dataclass
class WeatherData:
    """Structured weather data."""
    city: str
    temperature: Optional[float] = None
    description: Optional[str] = None
    humidity: Optional[int] = None
    wind_speed: Optional[float] = None
    source: str = "unknown"
    error: Optional[str] = None


class WeatherService:
    """Service for fetching weather data from multiple sources."""

    def __init__(self):
        self.api_key = config.weather_api_key
        self.base_url = config.weather_api_url
        self.timeout = config.weather_timeout
        self.meteo_url = config.meteo_kenya_url

    def get_weather(self, city: str) -> WeatherData:
        """
        Get weather for a city.
        Tries OpenWeatherMap first, falls back to generic guidance.
        """
        # Try OpenWeatherMap if API key is available
        if self.api_key:
            try:
                return self._fetch_openweathermap(city)
            except Exception as e:
                logger.warning(f"OpenWeatherMap failed for {city}: {e}")

        # Fallback: return guidance to check Meteo Kenya website
        return WeatherData(
            city=city,
            source="meteo_kenya",
            error=f"For detailed weather in {city}, please visit {self.meteo_url}"
        )

    def _fetch_openweathermap(self, city: str) -> WeatherData:
        """Fetch weather from OpenWeatherMap API."""
        url = f"{self.base_url}/weather"
        params = {
            "q": f"{city},KE",  # Default to Kenya
            "appid": self.api_key,
            "units": "metric"
        }

        try:
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            return WeatherData(
                city=city,
                temperature=data["main"]["temp"],
                description=data["weather"][0]["description"].capitalize(),
                humidity=data["main"]["humidity"],
                wind_speed=data["wind"]["speed"],
                source="openweathermap"
            )
        except requests.RequestException as e:
            logger.error(f"OpenWeatherMap request failed for {city}: {e}")
            return WeatherData(
                city=city,
                source="openweathermap",
                error=f"Weather service unavailable: {str(e)}"
            )

    def get_forecast(self, city: str, days: int = 3) -> list[WeatherData]:
        """Get multi-day forecast (requires API key)."""
        if not self.api_key:
            return [WeatherData(
                city=city,
                source="meteo_kenya",
                error=f"For {days}-day forecast, visit {self.meteo_url}"
            )]

        try:
            url = f"{self.base_url}/forecast"
            params = {
                "q": f"{city},KE",
                "appid": self.api_key,
                "units": "metric",
                "cnt": days * 8  # 8 forecasts per day (3-hour intervals)
            }
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            # Group by day and get daily summary
            daily = {}
            for item in data["list"]:
                date = item["dt_txt"].split(" ")[0]
                if date not in daily:
                    daily[date] = {
                        "temps": [],
                        "descriptions": [],
                        "humidity": [],
                        "wind": []
                    }
                daily[date]["temps"].append(item["main"]["temp"])
                daily[date]["descriptions"].append(item["weather"][0]["description"])
                daily[date]["humidity"].append(item["main"]["humidity"])
                daily[date]["wind"].append(item["wind"]["speed"])

            forecasts = []
            for date, values in list(daily.items())[:days]:
                forecasts.append(WeatherData(
                    city=f"{city} ({date})",
                    temperature=sum(values["temps"]) / len(values["temps"]),
                    description=max(set(values["descriptions"]), key=values["descriptions"].count).capitalize(),
                    humidity=int(sum(values["humidity"]) / len(values["humidity"])),
                    wind_speed=sum(values["wind"]) / len(values["wind"]),
                    source="openweathermap"
                ))
            return forecasts
        except Exception as e:
            logger.error(f"Forecast fetch failed for {city}: {e}")
            return [WeatherData(
                city=city,
                source="error",
                error=f"Could not fetch forecast: {str(e)}"
            )]


# Singleton instance
weather_service = WeatherService()
# made by Victor Mwangi, ICT student attached in KMSA
