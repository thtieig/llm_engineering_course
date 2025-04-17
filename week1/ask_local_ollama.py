#!/usr/bin/env python

# This script requires Ollama (https://ollama.com/) installed, with llama3.2 dowloaded
# Command <ollama pull llama3.2> might be required

import requests
from openai import OpenAI

# Load environment variables
ollama_via_openai = OpenAI(base_url='http://localhost:11434/v1', api_key='ollama')
ollama_model = "llama3.2"

# Ask for user input
myquestion = input("Enter your question: ")

# Create message payload
messages = [
    {"role": "user", "content": myquestion}
]

# Print the response
print("Asking:", myquestion, "\nThis is a LOCAL request to self-hosted LLM - it can take a few minutes to respond: BE PATIENT...\n")

# Make the API call using the client library
response = ollama_via_openai.chat.completions.create(
    model=ollama_model,
    messages=messages
)
print(response.choices[0].message.content)

