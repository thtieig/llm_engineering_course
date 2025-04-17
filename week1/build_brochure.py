#!/usr/bin/env python
import os
import requests
import json
import argparse
from typing import List
from dotenv import load_dotenv
from bs4 import BeautifulSoup
from openai import OpenAI

#-------------------------------------------------------------------#
# Global configuration
DEFAULT_WEBSITE = "https://www.ionos.co.uk"  # Default website for demos/testing

#-------------------------------------------------------------------#
# Display options

# By default, use simple terminal output. You can redirect the output into a .md file
JUPYTER_MODE = False

# Uncomment this section to enable Jupyter notebook support
# If not using Jupyter, leave this section commented out
"""
from IPython.display import Markdown, display, update_display
from IPython import get_ipython
JUPYTER_MODE = True
"""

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

# A class to represent a Webpage ***now with links***
class Website:
    """
    Create this Website object from the given url using the BeautifulSoup library
    A utility class to represent a Website that we have scraped, ***now with links***
    """

    def __init__(self, url):
        self.url = url
        response = requests.get(url, headers=headers)
        self.body = response.content
        soup = BeautifulSoup(self.body, 'html.parser')
        self.title = soup.title.string if soup.title else "No title found"
        if soup.body:
            for irrelevant in soup.body(["script", "style", "img", "input"]):
                irrelevant.decompose()
            self.text = soup.body.get_text(separator="\n", strip=True)
        else:
            self.text = ""
        links = [link.get('href') for link in soup.find_all('a')]
        self.links = [link for link in links if link]

    def get_contents(self):
        return f"Webpage Title:\n{self.title}\nWebpage Contents:\n{self.text}\n\n"
    
    # Function to quickly verify that the site gets processed properly (display limits)
    # >> How to use: create an instance of Class Website, and call the function 
    # site = Website("https://mysite.org")
    # site.debug_extract()
    def debug_extract(url, max_links=5, text_preview_length=200):
        print("Title:", url.title)
        print("Body:", str(url.body)[:text_preview_length] + "..." if len(str(url.body)) > text_preview_length else url.body)
        print("Links (show only", max_links,"):", url.links[:max_links] + ["..."] if len(url.links) > max_links else url.links)


# Debugging - verify that the website gets scraped, and links found
#s = Website(DEFAULT_WEBSITE)
#s.debug_extract()


# We instruct LLM to check the links on the main page, decide which one is relevant and summarise

# We tell what we want and state a clear format - "one shot prompting" 
link_system_prompt = "You are provided with a list of links found on a webpage. \
You are able to decide which of the links would be most relevant to include in a brochure about the company, \
such as links to an About page, or a Company page, or Careers/Jobs pages.\n"
link_system_prompt += "You MUST respond with ONLY RAW JSON data, no markdown formatting, no code blocks, no explanation. The exact format is:"
link_system_prompt += """
{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page", "url": "https://another.full.url/careers"}
    ]
}
"""

# We generate the user prompt to tell what to do with the links
def get_links_user_prompt(website):
    user_prompt = f"Here is the list of links on the website of {website.url} - "
    user_prompt += "please decide which of these are relevant web links for a brochure about the company, respond with the full https URL in JSON format. \
Do not include Terms of Service, Privacy, email links.\n"
    user_prompt += "Links (some might be relative links):\n"
    user_prompt += "\n".join(website.links)
    return user_prompt

# We call the API to get the relevant links in the requested format (link_system_prompt)
def get_links(url, model_name):
    website = Website(url)
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content": get_links_user_prompt(website)}
        ]
        # Remove the response_format parameter
    )
    result = response.choices[0].message.content
    # Strip any markdown code block formatting that might be present
    result = result.replace("```json", "").replace("```", "").strip()
    return json.loads(result)

# Extract all the information from the relevant links
def get_all_details(url, model_name):
    result = "Landing page:\n"
    result += Website(url).get_contents()
    links = get_links(url, model_name)
    #print("Found links:", links)
    for link in links["links"]:
        result += f"\n\n{link['type']}\n"
        result += Website(link["url"]).get_contents()
    return result


# New system prompt to instruct LLM to generate the brochure in markdown format
brochure_system_prompt = "You are an assistant that analyses the contents of several relevant pages from a company website \
and creates a short brochure about the company for prospective customers, investors and recruits. Respond in markdown.\
Include details of company culture, customers and careers/jobs if you have the information."

# New user prompt to analyse the full information extracted from the links etc
def get_brochure_user_prompt(company_name, url, model_name):
    brochure_user_prompt = f"You are looking at a company called: {company_name}\n"
    brochure_user_prompt += f"Here are the contents of its landing page and other relevant pages; use this information to build a short brochure of the company in markdown.\n"
    brochure_user_prompt += get_all_details(url, model_name)
    brochure_user_prompt = brochure_user_prompt[:5_000] # Truncate if more than 5,000 characters
    return brochure_user_prompt

# This is the actual API call (stream type) that creates the brochure
def stream_brochure(company_name, url, model_name):
    stream = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": get_brochure_user_prompt(company_name, url, model_name)}
          ],
        stream=True
    )
    
    response = ""
    # Jupyter notebook display mode
    if JUPYTER_MODE:
        display_handle = display(Markdown(""), display_id=True)
        for chunk in stream:
            response += chunk.choices[0].delta.content or ''
            response = response.replace("```","").replace("markdown", "")
            update_display(Markdown(response), display_id=display_handle.display_id)
    # Plain terminal output (produces markdown text that can be redirected to a file)
    else:
        for chunk in stream:
            content = chunk.choices[0].delta.content or ''
            print(content, end='', flush=True)
            response += content
        print("\n")  # Add line break after completion

def main():
    # In Jupyter mode, run with default settings and skip argparse
    if JUPYTER_MODE:
        website = Website(DEFAULT_WEBSITE)
        stream_brochure(website.title, website.url, model)
        return

    # For command line mode, use argparse
    parser = argparse.ArgumentParser(description='Summarise a website using LLM.')
    parser.add_argument('url', nargs='?', help='The URL of the website to summarise')
    parser.add_argument('--model', '-m', default=model, help=f'LLM model to use (default: {model})')
    
    args = parser.parse_args()
    
    # Handle the URL logic directly
    url = args.url if args.url else DEFAULT_WEBSITE
    if not args.url:
        print(f"No URL provided, using default: {DEFAULT_WEBSITE}")
        
    website = Website(url)
    stream_brochure(website.title, website.url, args.model)

if __name__ == "__main__":
    main()