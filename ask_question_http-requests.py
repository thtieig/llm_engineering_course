#!/usr/bin/env python

### NOTE: this version uses the HTTP request approach ###

import requests 
import os
from dotenv import load_dotenv

# Load environment variables in a file called .env

load_dotenv(override=True)
API_KEY = os.getenv('IONOS_API_KEY')
IONOS_API = "https://openai.inference.de-txl.ionos.com/v1/chat/completions"
HEADERS = {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}
MODEL='meta-llama/Llama-3.3-70B-Instruct'

# Check the key (if OK, disabled)

if not API_KEY:
    print("No API key was found - verify .env file")
#else:
#    print("API key found and looks good so far!")


# Question about generative AI in business applications
myquestion = "Describe some of the business applications of Generative AI"


messages = [
    {"role": "user", "content": myquestion}
]


payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False
}

print("Asking:", myquestion, "\nIt can take a few minutes to respond: BE PATIENT...\n")

response = requests.post(IONOS_API, json=payload, headers=HEADERS)
data = response.json()
print(data["choices"][0]["message"]["content"])

