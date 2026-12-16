"""
SIMPLE RULE-BASED CHATBOT
--------------------------
This bot has no "intelligence" - it just checks your message for
keywords and picks a matching response. This is how the earliest
chatbots (like ELIZA, from 1966) worked!

Run it with:  python simple_chatbot.py
Quit by typing: quit
"""

import random

# Each rule is a list of keywords to look for, and a list of
# possible responses to pick from if one of those keywords is found.
RULES = [
    (["hello", "hi", "hey"], [
        "Hey there! How's it going?",
        "Hi! What can I do for you?",
        "Hello! I'm a meteo chat. How are you?",
        "yo! What's mahn, How are you?",
    ]),
    (["Good morning", "morning"], [
        "Good morning! How's your day going so far?",
        "Morning! Hope you have a great day ahead.",
    ]),
    (["Good afternoon", "afternoon"], [
        "Good afternoon! How's your day going so far?",
        "Afternoon! Hope you're having a good day.",
    ]),
    (["Good evening", "evening"], [
        "Good evening! How's your day been?",
        "Evening! Hope you had a good day.",
    ]),
    (["how are you", "how're you"], [
        "I'm just a bunch of if-statements, but I'm doing great!",
        "Running smoothly, thanks for asking!",
        "I'm doing well! How about you?",
    ]),
    (["am fine", "am good", "i am good", "i am fine"], [
        "That's great to hear! How can I assist you today?",
        "Glad to hear that! What can I do for you?",
        "That's great! How can I help you today?",
    ]),
    (["what can you do", "what are your capabilities"], [
        "I can provide you with the latest weather updates. Just ask me about the weather in your city or any other location!",
        "if you want to know the weather updates, just ask me about the weather in your city or any other location!",
    ]),
    (["name", "what is your name"], [
        "I'm meteo chat, nice to meet you.",
    ]),
    (["weather", "forecast", "temperature", "climate", "can you provide the weather updates"], [
        "Sorry, I can provide you with the latest weather updates. Just ask me about the weather in your city or any other location!",
        "I cant provide the weather updates at the moment. You can refer to the website dashboard for the latest information"
        "I can't share the weather updates but you can look from the website dashboard for the latest information:https://meteo.go.ke/",        
    ]),
    (["thanks", "thank you"], [
        "You're welcome! I'm here to help.",
        "No problem! Let me know if you have any other questions.",
        "Anytime! I'm glad I could assist you.",
    ]),
    (["bye", "goodbye", "see you"], [
        "Goodbye! Thanks for chatting.",
        "See you later! Have a great day.",
        "Bye! Good luck with the forecast explorer. 👋"
    ]),
    (["help"], [
        "Try saying hello, asking my name, or asking how I am!",
        "You can also ask me about the weather in your city or any other location.",
        "If you want to exit, just type 'quit'.",
        
    ]),
]

DEFAULT_RESPONSES = [
    "I'm not sure how to respond to that yet.",
    "Can you rephrase that? I only understand a few things.",
    "Hmm, I don't have a rule for that one.",
    "Am trying my best to understand!",
    "Sorry, I don't understand that. Can you ask something else?",
    "i can't get what you are saying, but you can type 'help' to see what I can do.",
]


def get_response(user_message):
    """Look through our rules and find a matching response."""
    message_lower = user_message.lower()

    for keywords, responses in RULES:
        for keyword in keywords:
            if keyword in message_lower:
                return random.choice(responses)

    # No keyword matched - use a fallback response
    return random.choice(DEFAULT_RESPONSES)


def main():
    print("MeteoChat: Hi! Type 'quit' to exit.")

    while True:
        user_input = input("You: ")

        if user_input.lower() == "quit":
            print("MeteoChat: Goodbye!",)
            print("MeteoChat: Thanks for the chat, Bye")
            break

        response = get_response(user_input)
        print(f"MeteoChat: {response}")


if __name__ == "__main__":
    main()
    # made by victor mwangi an ICT student attached in KMSA
