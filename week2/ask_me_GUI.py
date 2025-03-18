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

system_message = "You are a helpful assistant"

def stream_question(prompt):
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": prompt}
      ]
    stream = ionos_client.chat.completions.create(
        model=ionos_model,
        messages=messages,
        stream=True
    )
    result = ""
    for chunk in stream:
        result += chunk.choices[0].delta.content or ""
        yield result

view = gr.Interface(
    fn=stream_question,
    inputs=[gr.Textbox(label="Your message:")],
    outputs=[gr.Markdown(label="Response:")],
    flagging_mode="never"
)
view.launch()