// MeteoChat - Frontend JavaScript
(function() {
    'use strict';

    // DOM Elements
    const messagesContainer = document.getElementById('messages');
    const chatForm = document.getElementById('chatForm');
    const messageInput = document.getElementById('messageInput');
    const sendButton = document.getElementById('sendButton');
    const typingIndicator = document.getElementById('typingIndicator');

    // State
    let isLoading = false;
    let messageId = 0;

    // Initialize
    function init() {
        chatForm.addEventListener('submit', handleSubmit);
        messageInput.addEventListener('keydown', handleKeydown);

        // Focus input on load
        messageInput.focus();

        // Add welcome message
        addWelcomeMessage();

        // Handle example chips
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('example-chip')) {
                messageInput.value = e.target.textContent.trim();
                messageInput.focus();
                handleSubmit(new Event('submit'));
            }
        });
    }

    function addWelcomeMessage() {
        const welcomeHtml = `
            <div class="welcome-message">
                <h2>Welcome to MeteoChat! 🌤️</h2>
                <p>Your Kenya weather assistant. Ask me about current conditions or forecasts.</p>
                <div class="welcome-examples">
                    <button class="example-chip" type="button">Weather in Nairobi</button>
                    <button class="example-chip" type="button">Forecast for Mombasa</button>
                    <button class="example-chip" type="button">How's the weather in Kisumu?</button>
                    <button class="example-chip" type="button">Temperature in Eldoret</button>
                </div>
                <p style="margin-top: 1rem; font-size: 0.8125rem; color: var(--text-muted);">
                    For official data, visit <a href="https://meteo.go.ke" target="_blank" rel="noopener" style="color: var(--accent);">meteo.go.ke</a>
                </p>
            </div>
        `;
        messagesContainer.insertAdjacentHTML('beforeend', welcomeHtml);
        scrollToBottom();
    }

    async function handleSubmit(e) {
        e.preventDefault();

        const message = messageInput.value.trim();
        if (!message || isLoading) return;

        // Clear input and disable
        messageInput.value = '';
        messageInput.disabled = true;
        sendButton.disabled = true;
        isLoading = true;

        // Remove welcome message if present
        const welcome = messagesContainer.querySelector('.welcome-message');
        if (welcome) welcome.remove();

        // Add user message
        addMessage(message, 'user');

        // Show typing indicator
        showTyping(true);

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Request failed');
            }

            // Hide typing, add bot response
            showTyping(false);
            addBotResponse(data);

        } catch (error) {
            showTyping(false);
            addErrorMessage(error.message);
        } finally {
            // Re-enable input
            messageInput.disabled = false;
            sendButton.disabled = false;
            isLoading = false;
            messageInput.focus();
        }
    }

    function handleKeydown(e) {
        // Send on Enter, but allow Shift+Enter for newlines (not needed for single-line)
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            chatForm.dispatchEvent(new Event('submit'));
        }
    }

    function addMessage(text, sender) {
        const id = ++messageId;
        const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const avatar = sender === 'user' ? '👤' : '🤖';
        const bubbleClass = sender === 'user' ? 'user' : 'bot';

        const html = `
            <div class="message ${bubbleClass}" data-id="${id}">
                <div class="message-avatar">${avatar}</div>
                <div class="message-content">
                    <div class="message-bubble">${escapeHtml(text)}</div>
                </div>
            </div>
        `;

        messagesContainer.insertAdjacentHTML('beforeend', html);
        scrollToBottom();
    }

    function addBotResponse(data) {
        const id = ++messageId;
        const avatar = '🤖';

        let html = `
            <div class="message bot" data-id="${id}">
                <div class="message-avatar">${avatar}</div>
                <div class="message-content">
                    <div class="message-bubble">${escapeHtml(data.response)}</div>
        `;

        // Add weather card if weather data exists
        if (data.weather_data && (data.weather_data.temperature !== null || data.weather_data.error)) {
            html += renderWeatherCard(data.weather_data);
        }

        html += '</div></div>';

        messagesContainer.insertAdjacentHTML('beforeend', html);
        scrollToBottom();
    }

    function renderWeatherCard(weather) {
        if (weather.error) {
            return `
                <div class="weather-card">
                    <h4>⚠️ Weather Info</h4>
                    <p style="color: var(--text-secondary);">${escapeHtml(weather.error)}</p>
                </div>
            `;
        }

        return `
            <div class="weather-card">
                <h4>📍 ${escapeHtml(weather.city)}</h4>
                <div class="weather-grid">
                    <div class="weather-item">
                        <span class="weather-label">Temperature</span>
                        <span class="weather-value">${weather.temperature?.toFixed(1) ?? '—'}°C</span>
                    </div>
                    <div class="weather-item">
                        <span class="weather-label">Condition</span>
                        <span class="weather-value">${escapeHtml(weather.description ?? '—')}</span>
                    </div>
                    <div class="weather-item">
                        <span class="weather-label">Humidity</span>
                        <span class="weather-value">${weather.humidity ?? '—'}%</span>
                    </div>
                    <div class="weather-item">
                        <span class="weather-label">Wind Speed</span>
                        <span class="weather-value">${weather.wind_speed ?? '—'} m/s</span>
                    </div>
                </div>
                <div class="weather-source">Source: ${escapeHtml(weather.source)}</div>
            </div>
        `;
    }

    function addErrorMessage(errorText) {
        const id = ++messageId;
        const avatar = '⚠️';

        const html = `
            <div class="message bot error" data-id="${id}">
                <div class="message-avatar">${avatar}</div>
                <div class="message-content">
                    <div class="message-bubble">Sorry, something went wrong: ${escapeHtml(errorText)}</div>
                </div>
            </div>
        `;

        messagesContainer.insertAdjacentHTML('beforeend', html);
        scrollToBottom();
    }

    function showTyping(show) {
        typingIndicator.hidden = !show;
        if (show) scrollToBottom();
    }

    function scrollToBottom() {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();