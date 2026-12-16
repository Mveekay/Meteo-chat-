"""
MeteoChat - A rule-based weather chatbot for Kenya Meteorological Department.
Integrates with weather APIs and provides guidance to meteo.go.ke.
"""
import random
import re
import logging
from typing import Optional
from dataclasses import dataclass
from weather_service import weather_service, WeatherData

logger = logging.getLogger(__name__)


@dataclass
class ChatResponse:
    """Structured chat response."""
    message: str
    weather_data: Optional[WeatherData] = None
    is_weather_query: bool = False


# Rule-based responses (keyword -> list of responses)
RULES = [
    (["hello", "hi", "hey", "habari", "salam"], [
        "Hey there! How's it going?",
        "Hi! What can I do for you?",
        "Hello! I'm MeteoChat, your Kenya weather assistant. How can I help?",
        "Habari! How can I assist you with weather today?",
    ]),
    (["good morning", "morning"], [
        "Good morning! How's your day going so far?",
        "Morning! Hope you have a great day ahead. Need a weather check?",
    ]),
    (["good afternoon", "afternoon"], [
        "Good afternoon! How's your day going so far?",
        "Afternoon! Hope you're having a good day. Want to know the weather?",
    ]),
    (["good evening", "evening"], [
        "Good evening! How's your day been?",
        "Evening! Hope you had a good day. Need weather info for tonight?",
    ]),
    (["how are you", "how're you", "uko aje"], [
        "I'm doing great! Ready to help with Kenya weather updates.",
        "Running smoothly! How can I assist you with weather today?",
        "I'm well, thanks for asking! What's the weather like where you are?",
    ]),
    (["am fine", "am good", "i am good", "i am fine", "niko sawa", "sawa"], [
        "That's great to hear! How can I assist you today?",
        "Glad to hear that! What weather info do you need?",
        "That's great! Which location's weather would you like to know?",
    ]),
    (["what can you do", "what are your capabilities", "help", "commands"], [
        "I can provide weather updates for any location in Kenya! Just ask me: 'What's the weather in Nairobi?' or 'Weather in Mombasa'",
        "I'm MeteoChat - ask me about current weather, forecasts, or visit meteo.go.ke for official Kenya Meteorological Department data.",
        "Try: 'Weather in Kisumu', 'Forecast for Nakuru', or just say hello!",
    ]),
    (["name", "what is your name", "who are you", "jina lako nani"], [
        "I'm MeteoChat, your Kenya weather assistant. Nice to meet you!",
        "My name is MeteoChat - I'm here to help with weather information.",
        "I am MeteoChat, your friendly weather bot for Kenya!",
    ]),
    (["thanks", "thank you", "ooh okay thank you", "ok", "okay", "asante", "asante sana"], [
        "You're welcome! I'm here to help.",
        "No problem! Let me know if you need weather for another location.",
        "Asante! Karibu tena for more weather updates.",
        "Anytime! Feel free to ask anytime.",
        "That's good to know. Welcome back anytime for weather info!",
    ]),
    (["bye", "goodbye", "see you", "kwaheri", "tutaonana"], [
        "Goodbye! Thanks for chatting. Stay weather-aware!",
        "Kwaheri! Have a great day and check back for weather updates.",
        "Bye! Good luck with your plans. Don't forget to check the forecast! 👋",
    ]),
    (["meteo.go.ke", "meteo kenya", "kenya meteorological", "official website"], [
        f"For official Kenya weather data, forecasts, and warnings, visit: https://meteo.go.ke",
        "The Kenya Meteorological Department's official website is https://meteo.go.ke - they have detailed forecasts, warnings, and climate data.",
        "Check https://meteo.go.ke for official weather advisories and detailed forecasts from the Kenya Meteorological Department.",
    ]),
]


DEFAULT_RESPONSES = [
    "I'm not sure how to respond to that yet. Try asking about weather in a Kenyan city!",
    "Can you rephrase that? I understand greetings, weather queries, and 'help'.",
    "Hmm, I don't have a rule for that one. Ask me about weather in Nairobi, Mombasa, or any Kenyan town!",
    "I'm trying my best to understand! Type 'help' to see what I can do.",
    "Sorry, I don't understand that. You can ask me: 'What's the weather in Eldoret?'",
    "I can't get what you're saying, but you can type 'help' to see what I can do.",
]


# Common Kenyan cities for better extraction
KENYAN_CITIES = [
    "nairobi", "mombasa", "kisumu", "nakuru", "eldoret", "thika", "malindi",
    "kitale", "garissa", "kakamega", "nyeri", "meru", "machakos", "kericho",
    "bomet", "narok", "kajiado", "kilifi", "kwale", "lamu", "taita", "taveta",
    "marsabit", "isikolo", "waji", "mandera", "turkana", "samburu", "laikipia",
    "nyandarua", "kiambu", "muranga", "kirinyaga", "embu", "kitui", "makueni",
    "tana river", "lamu", "taita taveta", "west pokot", "elgeyo marakwet",
    "nandi", "baringo", "uasingishu", "trans nzoia", "bungoma", "busia",
    "siaya", "kisii", "nyamira", "homa bay", "migori", "dodoma"
]


class MeteoChat:
    """Main chatbot class with rule-based responses and weather integration."""

    def __init__(self):
        self.conversation_history = []

    def extract_city(self, message: str) -> Optional[str]:
        """Extract city name from user message."""
        message_lower = message.lower()

        # Check for explicit city mentions
        for city in KENYAN_CITIES:
            if city in message_lower:
                return city.title()

        # Pattern: "weather in <city>", "forecast for <city>", "<city> weather"
        patterns = [
            r"weather in\s+([a-zA-Z\s]+)",
            r"forecast for\s+([a-zA-Z\s]+)",
            r"([a-zA-Z\s]+)\s+weather",
            r"temperature in\s+([a-zA-Z\s]+)",
        ]

        for pattern in patterns:
            match = re.search(pattern, message_lower)
            if match:
                city = match.group(1).strip()
                # Clean up common words
                city = re.sub(r"\b(in|for|the|at|current|today|now)\b", "", city).strip()
                if city and len(city) > 1:
                    return city.title()

        return None

    def is_weather_query(self, message: str) -> bool:
        """Check if message is asking for weather."""
        weather_keywords = [
            "weather", "forecast", "temperature", "climate", "rain", "sunny",
            "cloudy", "hot", "cold", "humid", "wind", "storm", "mwezi", "mvua",
            "joto", "baridi", "hewa", "tabia nchi"
        ]
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in weather_keywords)

    def get_rule_response(self, message: str) -> Optional[str]:
        """Get response from rule-based matching."""
        message_lower = message.lower()

        for keywords, responses in RULES:
            for keyword in keywords:
                if keyword in message_lower:
                    return random.choice(responses)

        return None

    def get_weather_response(self, city: str) -> ChatResponse:
        """Get weather data and format response."""
        weather_data = weather_service.get_weather(city)

        if weather_data.error:
            message = f"Weather for {city}: {weather_data.error}"
        elif weather_data.temperature is not None:
            message = (
                f"Weather in {city}:\n"
                f"🌡️ Temperature: {weather_data.temperature:.1f}°C\n"
                f"☁️ Condition: {weather_data.description}\n"
                f"💧 Humidity: {weather_data.humidity}%\n"
                f"💨 Wind: {weather_data.wind_speed} m/s\n"
                f"\nSource: {weather_data.source}"
            )
        else:
            message = f"Could not retrieve weather for {city}. Please try again or visit https://meteo.go.ke"

        return ChatResponse(
            message=message,
            weather_data=weather_data,
            is_weather_query=True
        )

    def get_response(self, user_message: str) -> ChatResponse:
        """Main entry point for getting a bot response."""
        # Check for weather query first
        if self.is_weather_query(user_message):
            city = self.extract_city(user_message)
            if city:
                return self.get_weather_response(city)
            else:
                return ChatResponse(
                    message="I'd be happy to check the weather! Which city or town in Kenya? (e.g., Nairobi, Mombasa, Kisumu)",
                    is_weather_query=True
                )

        # Check rule-based responses
        rule_response = self.get_rule_response(user_message)
        if rule_response:
            return ChatResponse(message=rule_response)

        # Default fallback
        return ChatResponse(message=random.choice(DEFAULT_RESPONSES))


# Backward compatibility function
def get_response(user_message: str) -> str:
    """Simple function for backward compatibility."""
    bot = MeteoChat()
    return bot.get_response(user_message).message


def main():
    """Run the chatbot in CLI mode."""
    print("MeteoChat: Hi! I'm your Kenya weather assistant. Type 'quit' to exit.")
    print("Try: 'Weather in Nairobi', 'Forecast for Mombasa', or just say hello!")

    bot = MeteoChat()

    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nMeteoChat: Goodbye! 👋")
            break

        if user_input.lower().strip() in ("quit", "exit", "bye"):
            print("MeteoChat: Goodbye! Thanks for chatting. Stay weather-aware! 👋")
            break

        response = bot.get_response(user_input)
        print(f"MeteoChat: {response.message}")


if __name__ == "__main__":
    main()
    # made by Victor mwangi an ICT student attached in KMSA
