#!/usr/bin/env python
import os
import requests
import argparse
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from openai import OpenAI

# Display-related imports (with fallbacks)
try:
    from IPython.display import Markdown, display
    from IPython import get_ipython
    JUPYTER_AVAILABLE = True
except ImportError:
    JUPYTER_AVAILABLE = False

try:
    from rich.console import Console
    from rich.markdown import Markdown as RichMarkdown
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

#-------------------------------------------------------------------#
# IONOS API block
load_dotenv(override=True)
api_key = os.getenv('IONOS_API_KEY')
if not api_key:
    print("No API key was found - verify .env file")

client = OpenAI(
    api_key=api_key,
    base_url="https://openai.inference.de-txl.ionos.com/v1"
)
model = "meta-llama/Llama-3.3-70B-Instruct"

#-------------------------------------------------------------------#

# Some websites need you to use proper headers when fetching them:
headers = {
 "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

# A class to represent a Webpage
class Website:
    def __init__(self, url):
        """
        Create this Website object from the given url using the BeautifulSoup library
        """
        self.url = url
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        self.title = soup.title.string if soup.title else "No title found"
        for irrelevant in soup.body(["script", "style", "img", "input"]):
            irrelevant.decompose()
        self.text = soup.body.get_text(separator="\n", strip=True)

# System prompt
system_prompt = "You are an assistant that analyses the contents of a website \
and provides a short summary, ignoring text that might be navigation related. \
Respond in markdown."

# A function that writes a User Prompt that asks for summaries of websites:
def user_prompt_for(website):
    user_prompt = f"You are looking at a website titled {website.title}"
    user_prompt += "\nThe contents of this website is as follows; \
please provide a short summary of this website in markdown. \
If it includes news or announcements, then summarise these too.\n\n"
    user_prompt += website.text
    return user_prompt

# DEBUG: See how this function creates exactly the format above
def messages_for(website):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_for(website)}
    ]

# Call the OpenAI API to summarise the website
def summarise(url, model_name=model):
    website = Website(url)
    response = client.chat.completions.create(
        model=model_name,
        messages=messages_for(website)
    )
    return response.choices[0].message.content

# Display the summary in appropriate format based on environment
def display_summary(url, model_name=model):
    summary = summarise(url, model_name)
    
    # Check if we're in Jupyter and it's available
    if JUPYTER_AVAILABLE and get_ipython() is not None:
        display(Markdown(summary))
    # If not Jupyter but Rich is available
    elif RICH_AVAILABLE:
        console = Console()
        console.print(RichMarkdown(summary))
    # Fallback to plain print
    else:
        print(summary)

def main():
    parser = argparse.ArgumentParser(description='Summarise a website using LLM.')
    parser.add_argument('url', nargs='?', help='The URL of the website to summarise')
    parser.add_argument('--model', '-m', default=model, help=f'LLM model to use (default: {model})')
    
    args = parser.parse_args()
    
    if args.url:
        display_summary(args.url, args.model)
    else:
        # Default URL for testing/demo if none provided
        default_url = "https://www.ionos.co.uk"
        print(f"No URL provided, using default: {default_url}")
        display_summary(default_url, args.model)

if __name__ == "__main__":
    main()