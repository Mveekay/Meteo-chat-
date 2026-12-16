"""
MeteoChat Web Application - Flask-based web interface for the weather chatbot.
"""
import logging
from flask import Flask, render_template, request, jsonify, session
from chatbot import MeteoChat, ChatResponse
from config import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = config.secret_key
app.config["DEBUG"] = config.debug

# Initialize chatbot
chatbot = MeteoChat()


@app.route("/")
def index():
    """Render the main chat interface."""
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    """API endpoint for chat messages."""
    try:
        data = request.get_json()
        if not data or "message" not in data:
            return jsonify({"error": "Missing 'message' in request"}), 400

        user_message = data["message"].strip()
        if not user_message:
            return jsonify({"error": "Empty message"}), 400

        # Get bot response
        response: ChatResponse = chatbot.get_response(user_message)

        return jsonify({
            "response": response.message,
            "is_weather_query": response.is_weather_query,
            "weather_data": {
                "city": response.weather_data.city if response.weather_data else None,
                "temperature": response.weather_data.temperature if response.weather_data else None,
                "description": response.weather_data.description if response.weather_data else None,
                "humidity": response.weather_data.humidity if response.weather_data else None,
                "wind_speed": response.weather_data.wind_speed if response.weather_data else None,
                "source": response.weather_data.source if response.weather_data else None,
                "error": response.weather_data.error if response.weather_data else None,
            } if response.weather_data else None
        })

    except Exception as e:
        logger.exception("Error processing chat message")
        return jsonify({"error": "Internal server error"}), 500


@app.route("/api/health")
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "MeteoChat"})


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(e):
    logger.exception("Server error")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(host=config.host, port=config.port, debug=config.debug)