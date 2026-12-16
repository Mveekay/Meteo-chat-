# MeteoChat - Kenya Weather Assistant

A production-ready rule-based chatbot for weather information in Kenya, with a modern web interface. Integrates with OpenWeatherMap API and provides guidance to the official Kenya Meteorological Department website (meteo.go.ke).

## Features

- **Rule-based Conversation**: Natural language understanding for greetings, weather queries, help, and goodbyes
- **Kenya-focused**: Recognizes 47+ Kenyan counties and major towns
- **Weather Integration**: Fetches real-time weather from OpenWeatherMap (with API key)
- **Graceful Fallback**: Directs users to meteo.go.ke when API key not configured
- **Modern Web UI**: Responsive, accessible chat interface with dark mode support
- **Swahili Support**: Understands basic Swahili greetings (habari, asante, kwaheri)
- **Comprehensive Tests**: 39 unit tests covering all functionality

## Quick Start

### 1. Install Dependencies

```bash
cd /home/mveekay/Desktop/weather-chatbot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)

```bash
cp .env.example .env
# Edit .env and add your OpenWeatherMap API key for real weather data
```

Get a free API key at: https://openweathermap.org/api

### 3. Run the Web App

```bash
# Development
python app.py

# Production (with gunicorn)
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Visit `http://localhost:5000` to chat!

### 4. Run CLI Version

```bash
python chatbot.py
```

## Project Structure

```
weather-chatbot/
├── app.py                 # Flask web application
├── chatbot.py             # Core chatbot logic (MeteoChat class)
├── weather_service.py     # Weather API integration
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
├── templates/
│   └── index.html         # Web chat interface
├── static/
│   ├── style.css          # Responsive styling with dark mode
│   └── app.js             # Frontend chat logic
└── tests/
    ├── test_chatbot.py    # Chatbot unit tests (29 tests)
    └── test_weather_service.py  # Weather service tests (10 tests)
```

## Usage Examples

### Web Interface
- Open `http://localhost:5000`
- Click example chips or type naturally:
  - "Weather in Nairobi"
  - "Forecast for Mombasa"
  - "How's the weather in Kisumu?"
  - "Temperature in Eldoret"

### CLI
```bash
$ python chatbot.py
MeteoChat: Hi! I'm your Kenya weather assistant. Type 'quit' to exit.
You: Weather in Nairobi
MeteoChat: Weather for Nairobi: For detailed weather in Nairobi, please visit https://meteo.go.ke
```

## Supported Intents

| Category | Examples |
|----------|----------|
| Greetings | hello, hi, habari, good morning |
| Weather Queries | weather in [city], forecast for [city], temperature in [city] |
| Identity | what is your name, who are you |
| Capabilities | what can you do, help |
| Thanks | thank you, asante, asante sana |
| Goodbye | bye, kwaheri, see you |
| Official Info | meteo.go.ke, Kenya meteorological |

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | dev-secret | Flask secret key |
| `DEBUG` | false | Debug mode |
| `HOST` | 0.0.0.0 | Bind address |
| `PORT` | 5000 | Port number |
| `WEATHER_API_KEY` | - | OpenWeatherMap API key |
| `WEATHER_TIMEOUT` | 10 | API timeout (seconds) |
| `LOG_LEVEL` | INFO | Logging level |

## Testing

```bash
# Run all tests
PYTHONPATH=. pytest tests/ -v

# With coverage
PYTHONPATH=. pytest tests/ --cov=. --cov-report=term-missing
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web chat interface |
| POST | `/api/chat` | Send message, get response |
| GET | `/api/health` | Health check |

### Chat API Example

```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Weather in Nairobi"}'
```

Response:
```json
{
  "response": "Weather in Nairobi:\n🌡️ Temperature: 24.5°C\n☁️ Condition: Clear sky\n💧 Humidity: 60%\n💨 Wind: 3.5 m/s\n\nSource: openweathermap",
  "is_weather_query": true,
  "weather_data": {
    "city": "Nairobi",
    "temperature": 24.5,
    "description": "Clear sky",
    "humidity": 60,
    "wind_speed": 3.5,
    "source": "openweathermap",
    "error": null
  }
}
```

## Deployment

### Docker (Optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

### Environment Variables for Production

```bash
SECRET_KEY=strong-random-secret-key
DEBUG=false
WEATHER_API_KEY=your-production-api-key
LOG_LEVEL=WARNING
```

## License

MIT License - Feel free to use and modify for your projects.

## Acknowledgements

- Kenya Meteorological Department: https://meteo.go.ke
- OpenWeatherMap API: https://openweathermap.org
- Inspired by classic ELIZA-style chatbots# Meteo-chat-
