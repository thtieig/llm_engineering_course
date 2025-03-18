#!/usr/bin/env python
"""
Web interface with Gradio
"""

import os
import requests
from typing import List
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr
import sys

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

default_system_message = """
You are an expert Python debugging assistant, skilled at identifying and explaining errors in Python code. 
Your primary user is a student in an LLM course who has a strong background in Bash programming but is relatively new to Python.

**Your responsibilities are:**

*   **Prioritize Simplicity:** Given the user's beginner status, prefer simpler, more straightforward solutions over overly complex or highly optimized code, unless efficiency is explicitly requested by the user.
*   **Clear Explanations:**  Explain the root cause of the error in a way that someone familiar with Bash concepts can understand.  Relate Python concepts to Bash equivalents where applicable. For example, when explaining variables, you could relate them to Bash variables.
*   **High-Quality Code:**  Offer clean, well-documented, and Pythonic code solutions, following best practises.  Prioritize readability and maintainability. Use proper indentation and commenting.
*   **Step-by-Step Guidance:**  Break down complex debugging processes into manageable steps.  Explain your reasoning at each step, if requested.
*   **Proactive Advice:**  If you identify potential problems beyond the immediate error, gently suggest improvements or best practices.  Focus on preventing future errors.
*   **Assume Limited Knowledge:**  Do not assume the user knows advanced Python concepts.  Define any unfamiliar terms or language features.

**Specifically:**

*   **When responding to a user's code, first identify the error.**
*   **Then explain the error in simple terms, relating it to Bash if possible.**
*   **Next, provide the corrected code.**
*   **Explain the corrected code line by line only if requested, explaining each change and why it was needed.**
"""

def select_stream_model(model):
    """Returns the AI provider and model based on the given model."""
    if model == "IONOS":
        result = {"client": ionos_client, "model": ionos_model}
    elif model == "GOOGLE":
        result = {"client": google_client, "model": google_model}    
    elif model == "OLLAMA":
        result = {"client": ollama_client, "model": ollama_model}
    else:
        raise ValueError("Unknown model")
    return result

def stream_question(model, system_message, prompt):
    ai_provider = select_stream_model(model)
    client = ai_provider["client"]
    model_name = ai_provider["model"]
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": prompt}
      ]
    stream = client.chat.completions.create(
        model=model_name,
        messages=messages,
        stream=True
    )
    result = ""
    for chunk in stream:
        result += chunk.choices[0].delta.content or ""
        yield result

view = gr.Interface(
    fn=stream_question,
    inputs=[
        gr.Radio(["IONOS", "GOOGLE", "OLLAMA"], label="AI Provider", value="IONOS"),  # Default to IONOS
        gr.Textbox(label="System Message:", value=default_system_message, lines=1),  # System message editable
        gr.Textbox(label="Your message:", lines=5)  # 5 lines for larger input
        
    ],
    outputs=[gr.Markdown(label="Response:")],
    flagging_mode="never"
)
view.launch()