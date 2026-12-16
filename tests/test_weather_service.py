"""
Tests for WeatherService.
Run with: pytest tests/ -v
"""
import pytest
from unittest.mock import patch, MagicMock
from weather_service import WeatherService, WeatherData


class TestWeatherService:
    """Test cases for WeatherService."""

    @pytest.fixture
    def service(self):
        """Create a weather service instance."""
        return WeatherService()

    def test_weather_data_creation(self):
        """Test WeatherData dataclass."""
        data = WeatherData(city="Nairobi", temperature=25.5, description="Sunny")
        assert data.city == "Nairobi"
        assert data.temperature == 25.5
        assert data.description == "Sunny"
        assert data.source == "unknown"
        assert data.error is None

    def test_weather_data_with_error(self):
        """Test WeatherData with error."""
        data = WeatherData(city="Nairobi", error="API failed")
        assert data.error == "API failed"
        assert data.temperature is None

    @patch('weather_service.requests.get')
    def test_fetch_openweathermap_success(self, mock_get, service):
        """Test successful OpenWeatherMap fetch."""
        # Mock response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "main": {"temp": 25.5, "humidity": 60},
            "weather": [{"description": "clear sky"}],
            "wind": {"speed": 3.5}
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        # Need to set API key for this test
        service.api_key = "test-key"

        result = service._fetch_openweathermap("Nairobi")

        assert isinstance(result, WeatherData)
        assert result.city == "Nairobi"
        assert result.temperature == 25.5
        assert result.description == "Clear sky"
        assert result.humidity == 60
        assert result.wind_speed == 3.5
        assert result.source == "openweathermap"
        mock_get.assert_called_once()

    @patch('weather_service.requests.get')
    def test_fetch_openweathermap_failure(self, mock_get, service):
        """Test OpenWeatherMap fetch failure."""
        import requests
        mock_get.side_effect = requests.RequestException("Network error")
        service.api_key = "test-key"

        result = service._fetch_openweathermap("Nairobi")

        assert isinstance(result, WeatherData)
        assert result.error is not None
        assert "Network error" in result.error or "Failed" in result.error

    def test_get_weather_no_api_key(self, service):
        """Test get_weather without API key returns Meteo Kenya guidance."""
        service.api_key = None
        result = service.get_weather("Nairobi")

        assert isinstance(result, WeatherData)
        assert result.source == "meteo_kenya"
        assert "meteo.go.ke" in result.error

    @patch('weather_service.requests.get')
    def test_get_forecast_no_api_key(self, mock_get, service):
        """Test forecast without API key."""
        service.api_key = None
        results = service.get_forecast("Nairobi", days=3)

        assert len(results) == 1
        assert results[0].source == "meteo_kenya"
        assert "meteo.go.ke" in results[0].error

    @patch('weather_service.requests.get')
    def test_get_forecast_success(self, mock_get, service):
        """Test successful forecast fetch."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "list": [
                {"dt_txt": "2024-01-01 00:00:00", "main": {"temp": 25, "humidity": 60}, "weather": [{"description": "clear"}], "wind": {"speed": 3}},
                {"dt_txt": "2024-01-01 03:00:00", "main": {"temp": 24, "humidity": 65}, "weather": [{"description": "clear"}], "wind": {"speed": 2}},
                {"dt_txt": "2024-01-02 00:00:00", "main": {"temp": 26, "humidity": 55}, "weather": [{"description": "clouds"}], "wind": {"speed": 4}},
            ]
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response
        service.api_key = "test-key"

        results = service.get_forecast("Nairobi", days=2)

        assert len(results) == 2
        assert all(r.source == "openweathermap" for r in results)
        assert results[0].city.startswith("Nairobi")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])