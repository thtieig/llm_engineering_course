#!/usr/bin/env python
"""
A script to simulate a conversation between three AI models using OpenAI-compatible APIs.
One model is configured to be argumentative, one is polite and agreeable,
and the third acts as a mediator between them.

This structure can be used to reflect a longer conversation history:

[
    {"role": "system", "content": "system message here"},
    {"role": "user", "content": "first user prompt here"},
    {"role": "assistant", "content": "the assistant's response"},
    {"role": "user", "content": "the new user prompt"},
]

The OpenAI chat format uses a specific convention:
> "system" - Instructions that define the AI's behavior (appears only once at the beginning)
> "user" - Messages that come FROM others TO the AI model
> "assistant" - Messages that are FROM the AI model itself (its own previous responses)

And we can use this approach to engage in a longer interaction with history.
"""
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv(override=True)

#-------------------------------------------------------------------#
# Configure IONOS client
ionos_api_key = os.getenv('IONOS_API_KEY')
if not ionos_api_key:
    print("No IONOS API key was found - verify .env file")
    sys.exit(1)

ionos_client = OpenAI(
    api_key=ionos_api_key,
    base_url="https://openai.inference.de-txl.ionos.com/v1"
)
ionos_model = "meta-llama/Llama-3.3-70B-Instruct"
#-------------------------------------------------------------------#
# Configure Google GenAI client (OpenAI Compatiple version)
google_api_key = os.getenv('GOOGLE_API_KEY')
if not google_api_key:
    print("No GOOGLE API key was found - verify .env file")
    sys.exit(1)

google_client = OpenAI(
    api_key=google_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
google_model = "gemini-2.0-flash"
#-------------------------------------------------------------------#
# Configure Ollama client
ollama_client = OpenAI(
    base_url='http://localhost:11434/v1',
    api_key='ollama'
)
ollama_model = "llama3.2"
#-------------------------------------------------------------------#

# Define personality systems for each bot
bot1_system = "You are a chatbot who is very argumentative; you disagree with anything in the conversation and you challenge everything, in a snarky way."
bot2_system = "You are a very polite, courteous chatbot. You try to agree with everything the other person says, or find common ground. If the other person is argumentative, you try to calm them down and keep chatting."
bot3_system = "You are a mediator chatbot. Your job is to help the argumentative bot and the polite bot find common ground and have a productive conversation. Offer balanced perspectives and gentle suggestions to move the discussion forward."

# Initial messages to start the conversation (also Message History Storage)
bot1_messages = ["Hi there"]
bot2_messages = ["Hi"]
bot3_messages = ["Hello to both of you. I'm here to facilitate our conversation."]

# Set number of rounds of conversation
repeatfor = 5

def call_model(client, model, system_message, conversation_history):
    """
    Generic function to call any OpenAI-compatible model with conversation history.
    
    Args:
        client: The OpenAI client (ionos_client, google_client, or ollama_client)
        model: Model name to use
        system_message: The system message that defines the bot's personality
        conversation_history: List of dictionaries with conversation history
    
    Returns:
        The model's response text
    """
    messages = [{"role": "system", "content": system_message}]
    messages.extend(conversation_history)
    
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=300
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"Error calling model: {e}")
        return "Sorry, I couldn't respond due to an error."

# Run the conversation
print(f"Bot1 (Argumentative):\n{bot1_messages[0]}\n")
print(f"Bot2 (Polite):\n{bot2_messages[0]}\n")
print(f"Bot3 (Mediator):\n{bot3_messages[0]}\n")

# Keep track of the full conversation history
conversation_history = []

for i in range(repeatfor):
    # Update conversation history for Bot1
    bot1_conversation = []
    for idx in range(len(bot1_messages[:-1])):
        bot1_conversation.append({"role": "assistant", "content": bot1_messages[idx]})
        bot1_conversation.append({"role": "user", "content": bot2_messages[idx]})
        if idx < len(bot3_messages):
            bot1_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[idx]}"})
    bot1_conversation.append({"role": "user", "content": bot2_messages[-1]})
    if len(bot3_messages) >= len(bot1_messages):
        bot1_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[-1]}"})
    
    # Call Bot1 (Argumentative) - Using IONOS
    bot1_next = call_model(ionos_client, ionos_model, bot1_system, bot1_conversation)
    print(f"Bot1 (Argumentative):\n{bot1_next}\n")
    bot1_messages.append(bot1_next)
    
    # Update conversation history for Bot2
    bot2_conversation = []
    for idx in range(len(bot1_messages[:-1])):
        bot2_conversation.append({"role": "user", "content": bot1_messages[idx]})
        bot2_conversation.append({"role": "assistant", "content": bot2_messages[idx]})
        if idx < len(bot3_messages):
            bot2_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[idx]}"})
    bot2_conversation.append({"role": "user", "content": bot1_messages[-1]})
    if len(bot3_messages) >= len(bot2_messages):
        bot2_conversation.append({"role": "user", "content": f"[Mediator says]: {bot3_messages[-1]}"})
    
    # Call Bot2 (Polite) - Using Google
    bot2_next = call_model(google_client, google_model, bot2_system, bot2_conversation)
    print(f"Bot2 (Polite):\n{bot2_next}\n")
    bot2_messages.append(bot2_next)
    
    # Update conversation history for Bot3 (Mediator)
    bot3_conversation = []
    for idx in range(min(len(bot1_messages)-1, len(bot2_messages)-1)):
        bot3_conversation.append({"role": "user", "content": f"[Argumentative Bot says]: {bot1_messages[idx]}"})
        bot3_conversation.append({"role": "user", "content": f"[Polite Bot says]: {bot2_messages[idx]}"})
        if idx < len(bot3_messages):
            bot3_conversation.append({"role": "assistant", "content": bot3_messages[idx]})
    
    # Add the latest messages from both bots
    bot3_conversation.append({"role": "user", "content": f"[Argumentative Bot says]: {bot1_messages[-1]}"})
    bot3_conversation.append({"role": "user", "content": f"[Polite Bot says]: {bot2_messages[-1]}"})
    
    # Call Bot3 (Mediator) - Using Ollama
    bot3_next = call_model(ollama_client, ollama_model, bot3_system, bot3_conversation)
    print(f"Bot3 (Mediator):\n{bot3_next}\n")
    bot3_messages.append(bot3_next)