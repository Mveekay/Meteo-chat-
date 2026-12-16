"""
Tests for MeteoChat chatbot.
Run with: pytest tests/ -v
"""
import pytest
from chatbot import MeteoChat, ChatResponse, get_response


class TestMeteoChat:
    """Test cases for MeteoChat class."""

    @pytest.fixture
    def bot(self):
        """Create a fresh chatbot instance."""
        return MeteoChat()

    # --- Greeting Tests ---
    def test_greeting_hello(self, bot):
        response = bot.get_response("hello")
        assert isinstance(response, ChatResponse)
        assert response.message
        assert not response.is_weather_query

    def test_greeting_hi(self, bot):
        response = bot.get_response("hi there")
        assert response.message
        assert not response.is_weather_query

    def test_greeting_habari(self, bot):
        response = bot.get_response("habari")
        assert response.message
        assert not response.is_weather_query

    # --- Weather Query Tests ---
    def test_weather_query_detected(self, bot):
        response = bot.get_response("What's the weather in Nairobi?")
        assert response.is_weather_query
        assert response.weather_data is not None
        assert response.weather_data.city == "Nairobi"

    def test_weather_query_mombasa(self, bot):
        response = bot.get_response("Weather in Mombasa")
        assert response.is_weather_query
        assert response.weather_data.city == "Mombasa"

    def test_weather_query_kisumu(self, bot):
        response = bot.get_response("How's the weather in Kisumu?")
        assert response.is_weather_query
        assert response.weather_data.city == "Kisumu"

    def test_weather_query_no_city(self, bot):
        response = bot.get_response("What's the weather?")
        assert response.is_weather_query
        assert "which city" in response.message.lower()

    def test_weather_forecast_query(self, bot):
        response = bot.get_response("Forecast for Nakuru")
        assert response.is_weather_query
        assert response.weather_data.city == "Nakuru"

    def test_temperature_query(self, bot):
        response = bot.get_response("Temperature in Eldoret")
        assert response.is_weather_query
        assert response.weather_data.city == "Eldoret"

    # --- Name/Identity Tests ---
    def test_name_query(self, bot):
        response = bot.get_response("What is your name?")
        assert "MeteoChat" in response.message

    def test_who_are_you(self, bot):
        response = bot.get_response("Who are you?")
        assert "MeteoChat" in response.message

    # --- Help/Capabilities Tests ---
    def test_help_query(self, bot):
        response = bot.get_response("help")
        assert response.message
        assert not response.is_weather_query

    def test_capabilities_query(self, bot):
        response = bot.get_response("What can you do?")
        assert "weather" in response.message.lower()

    # --- Thanks/Politeness Tests ---
    def test_thanks(self, bot):
        response = bot.get_response("Thank you")
        assert response.message
        assert not response.is_weather_query

    def test_asante(self, bot):
        response = bot.get_response("Asante sana")
        assert response.message
        assert not response.is_weather_query

    # --- Goodbye Tests ---
    def test_bye(self, bot):
        response = bot.get_response("Goodbye")
        assert response.message
        assert not response.is_weather_query

    def test_kwaheri(self, bot):
        response = bot.get_response("Kwaheri")
        assert response.message

    # --- Meteo Kenya Link Tests ---
    def test_meteo_link(self, bot):
        response = bot.get_response("meteo.go.ke")
        assert "meteo.go.ke" in response.message

    def test_official_website(self, bot):
        response = bot.get_response("Kenya meteorological department")
        assert "meteo.go.ke" in response.message

    # --- Default/Fallback Tests ---
    def test_unknown_input(self, bot):
        response = bot.get_response("xyz123 random gibberish")
        assert response.message
        assert not response.is_weather_query
        # Should be one of the default responses
        assert len(response.message) > 0

    # --- City Extraction Tests ---
    def test_extract_city_explicit(self, bot):
        city = bot.extract_city("Weather in Nairobi")
        assert city == "Nairobi"

    def test_extract_city_lowercase(self, bot):
        city = bot.extract_city("weather in mombasa")
        assert city == "Mombasa"

    def test_extract_city_forecast_pattern(self, bot):
        city = bot.extract_city("forecast for Kisumu")
        assert city == "Kisumu"

    def test_extract_city_natural(self, bot):
        city = bot.extract_city("How's the weather in Nakuru today?")
        assert city == "Nakuru"

    def test_extract_city_none(self, bot):
        city = bot.extract_city("What's the weather?")
        assert city is None

    def test_extract_city_known_kenyan(self, bot):
        # Test various Kenyan cities
        for city_name in ["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret", "Thika"]:
            city = bot.extract_city(f"weather in {city_name.lower()}")
            assert city == city_name, f"Failed for {city_name}"

    # --- Weather Query Detection Tests ---
    def test_is_weather_query_positive(self, bot):
        assert bot.is_weather_query("weather in Nairobi")
        assert bot.is_weather_query("forecast for Mombasa")
        assert bot.is_weather_query("temperature today")
        assert bot.is_weather_query("will it rain?")
        assert bot.is_weather_query("how hot is it?")
        assert bot.is_weather_query("mvua")  # Swahili rain

    def test_is_weather_query_negative(self, bot):
        assert not bot.is_weather_query("hello there")
        assert not bot.is_weather_query("what is your name")
        assert not bot.is_weather_query("thank you")
        assert not bot.is_weather_query("goodbye")

    # --- Backward Compatibility ---
    def test_get_response_function(self):
        """Test the backward-compatible get_response function."""
        response = get_response("hello")
        assert isinstance(response, str)
        assert len(response) > 0

    def test_get_response_weather(self):
        response = get_response("weather in Nairobi")
        assert "Nairobi" in response
        assert "weather" in response.lower() or "temperature" in response.lower()


class TestChatResponse:
    """Test ChatResponse dataclass."""

    def test_chat_response_creation(self):
        response = ChatResponse(message="Hello!")
        assert response.message == "Hello!"
        assert response.weather_data is None
        assert response.is_weather_query is False

    def test_chat_response_with_weather(self):
        from weather_service import WeatherData
        weather = WeatherData(city="Nairobi", temperature=25.0, description="Sunny")
        response = ChatResponse(message="Weather...", weather_data=weather, is_weather_query=True)
        assert response.is_weather_query
        assert response.weather_data.city == "Nairobi"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])