#!/usr/bin/env python3
"""
Scrape IONOS Cloud Product User Guides and generate consolidated Markdown files per product.

This script:
 1. Fetches the main docs page and parses the "Product User Guides" section to identify categories and product overview URLs.
 2. For each product, performs a breadth-first crawl of all internal documentation pages under that product's path.
 3. Converts each page's main content to Markdown and appends it to a single <product>.md file within a category folder.
 4. Packages the resulting ionos_docs/ directory into ionos_docs.zip.

Requirements:
    pip install requests beautifulsoup4 markdownify

Usage:
    python scrape_ionos_docs.py

Outputs:
  - ionos_docs/<category_slug>/<product_slug>.md
  - ionos_docs.zip archive
"""
import os
import re
import sys
import zipfile
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md

BASE_URL = "https://docs.ionos.com/cloud"
OUTPUT_DIR = "ionos_docs"
ZIP_NAME = "ionos_docs.zip"
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 " \
             "(KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"
HEADERS = {"User-Agent": USER_AGENT}


def slugify(text):
    """Sanitize text to a filesystem-safe slug."""
    slug = re.sub(r'[^a-zA-Z0-9 _-]', '', text)
    return slug.strip().lower().replace(' ', '_')


def fetch_soup(url):
    resp = requests.get(url, headers=HEADERS)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, 'html.parser')


def parse_product_user_guides():
    """Parse the main page to extract categories and product overview links."""
    soup = fetch_soup(BASE_URL)
    # Find the h2 "Product User Guides"
    h2 = None
    for tag in soup.find_all(['h2']):
        if 'Product User Guides' in tag.get_text():
            h2 = tag
            break
    if not h2:
        print("Error: 'Product User Guides' section not found.")
        sys.exit(1)

    categories = {}
    # Iterate over siblings until next h2
    sib = h2.find_next_sibling()
    current_cat = None
    while sib and not (sib.name == 'h2'):
        if sib.name == 'h3':  # category title
            current_cat = sib.get_text(strip=True)
            categories[current_cat] = []
        elif sib.name in ['div', 'ul', 'p'] and current_cat:
            # find links within
            for a in sib.find_all('a', href=True):
                href = a['href'].strip()
                if href.startswith('/cloud'):
                    url = 'https://docs.ionos.com' + href
                    title = a.get_text(strip=True)
                    categories[current_cat].append({'title': title, 'url': url})
        sib = sib.find_next_sibling()
    return categories


def crawl_product_pages(base_url):
    """Crawl all pages under a product's base URL."""
    to_visit = {base_url}
    visited = set()
    pages = []

    while to_visit:
        url = to_visit.pop()
        if url in visited:
            continue
        visited.add(url)
        try:
            soup = fetch_soup(url)
        except Exception as e:
            print(f"Warning: failed to fetch {url}: {e}")
            continue
        pages.append({'url': url, 'soup': soup})
        # find internal links under same product path
        for a in soup.find_all('a', href=True):
            href = a['href'].strip()
            if href.startswith('/cloud'):
                full = 'https://docs.ionos.com' + href
            elif href.startswith(BASE_URL):
                full = href
            else:
                continue
            if full.startswith(base_url) and full not in visited:
                to_visit.add(full)
    # Sort pages by URL to maintain consistent order
    pages.sort(key=lambda p: p['url'])
    return pages


def convert_pages_to_markdown(pages):
    """Convert list of pages (url+soup) to combined Markdown string."""
    md_chunks = []
    for page in pages:
        soup = page['soup']
        # Derive heading from page title
        title_tag = soup.find('h1') or soup.find('title')
        title = title_tag.get_text(strip=True) if title_tag else page['url']
        md_chunks.append(f"# {title}\n")
        main = soup.find('main') or soup.body
        html = str(main)
        md_body = md(html, heading_style="ATX")
        md_chunks.append(md_body)
        md_chunks.append('\n---\n')
    return '\n'.join(md_chunks)


def main():
    categories = parse_product_user_guides()
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for cat, products in categories.items():
        cat_slug = slugify(cat)
        cat_dir = os.path.join(OUTPUT_DIR, cat_slug)
        os.makedirs(cat_dir, exist_ok=True)
        for prod in products:
            print(f"Processing product: {prod['title']}")
            base_url = prod['url']
            pages = crawl_product_pages(base_url)
            if not pages:
                print(f"No pages found for {prod['title']} ({base_url})")
                continue
            content = convert_pages_to_markdown(pages)
            fname = slugify(prod['title']) + '.md'
            path = os.path.join(cat_dir, fname)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Saved Markdown: {path}")

    # Create ZIP
    with zipfile.ZipFile(ZIP_NAME, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(OUTPUT_DIR):
            for file in files:
                full = os.path.join(root, file)
                arc = os.path.relpath(full, OUTPUT_DIR)
                zipf.write(full, arc)
    print(f"Archive created: {ZIP_NAME}")

if __name__ == '__main__':
    main()

