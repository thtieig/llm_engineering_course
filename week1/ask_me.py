#!/usr/bin/env python

# Script uses IONOS by default to answer an input question.
# If flag --local is provided, it will use OLLAMA locally installed, instead

import os
import sys
import requests
from dotenv import load_dotenv
from openai import OpenAI

# Check for --local flag
use_local = "--local" in sys.argv

#-------------------------------------------------------------------#
# Load OLLAMA API block if asked to answer with local LLM
if use_local:
    ollama_via_openai = OpenAI(
        base_url='http://localhost:11434/v1', 
        api_key='ollama'
    )
    ollama_model = "llama3.2"
#-------------------------------------------------------------------#
# Default: use IONOS API 
else:
    load_dotenv(override=True)
    ionos_api_key = os.getenv('IONOS_API_KEY')
    if not ionos_api_key:
        print("No API key was found - verify .env file")
        sys.exit(1)
    ionos_via_openai = OpenAI(
        api_key=ionos_api_key,
        base_url="https://openai.inference.de-txl.ionos.com/v1"
    )
    ionos_model = "meta-llama/Llama-3.3-70B-Instruct"
#-------------------------------------------------------------------#

# Ask for user input
myquestion = input("Enter your question: ")

system_prompt = "You are a helpful technical tutor who answers questions about python code, software engineering, data science and LLMs"
user_prompt = "Please give a detailed explanation to the following question: " + myquestion
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

if use_local:
    # Answer with OLLAMA
    print ("Asking OLLAMA - Model", ollama_model, ":\n", 
           myquestion, 
           "\nThis is a LOCAL request to self-hosted LLM - it can take a few minutes to respond: BE PATIENT...\n"
           )
    response = ollama_via_openai.chat.completions.create(
        model=ollama_model,
        messages=messages,
        stream=True
    )
    # Print streamed response for OLLAMA
    for chunk in response:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print("\n")
else:
    # Answer with IONOS
    print ("Asking IONOS - Model", ionos_model, ":\n", 
           myquestion, 
           "\n\n"
           )
    response = ionos_via_openai.chat.completions.create(
        model=ionos_model,
        messages=messages,
        stream=True
    )
    # Print streamed response for IONOS
    for chunk in response:
        if chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print("\n")