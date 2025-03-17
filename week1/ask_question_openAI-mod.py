#!/usr/bin/env python

### NOTE: IONOS AI API is compatible with OpenAI. Using OpenAI python module with IONOS API ###

# Approach using OpenAI Python module instead of "HTTP request"

import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv(override=True)
api_key = os.getenv('IONOS_API_KEY')

# Warn if the API key is missing
if not api_key:
    print("No API key was found - verify .env file")

# Initialise the OpenAI client with IONOS endpoint
client = OpenAI(
    api_key=api_key,
    base_url="https://openai.inference.de-txl.ionos.com/v1"
)

# Define the model
MODEL = "meta-llama/Llama-3.3-70B-Instruct"

# Question about generative AI in business applications
myquestion = "Describe some of the business applications of Generative AI"



# Create message payload
messages = [
    {"role": "user", "content": myquestion}
]

# Print the response
print("Asking:", myquestion, "\nIt can take a few minutes to respond: BE PATIENT...\n")

# Make the API call using the client library
response = client.chat.completions.create(
    model=MODEL,
    messages=messages
)
print(response.choices[0].message.content)
