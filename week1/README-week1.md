# Week 1: Foundations and First Projects

This directory contains the scripts and materials developed during the first week of the "LLM Engineering: Master AI and Large Language Models" course. This week focused on fundamental interactions with Large Language Models (LLMs) using various methods, and building the first project of the course: An AI-powered brochure generator. The purpose of this week is to get familiar with the different ways to interact with LLMs, and to start building practical applications.

## Contents
- [`ask_question_http-requests.py`](./ask_question_http-requests.py): Script that demonstrates how to make HTTP requests to the IONOS API to interact with Llama 3.3 70B model for text generation.
- [`ask_question_openAI-mod.py`](./ask_question_openAI-mod.py): Script that demonstrates how to use OpenAI Python module with the IONOS API to interact with Llama 3.3 70B model for text generation.
- [`ask_local_ollama.py`](./ask_local_ollama.py): Similar to the previous scripts, but it uses a local installation of [Ollama](https://ollama.com/) with model Llama 3.2 to answer questions.  
- [`summarise_website.py`](./summarise_website.py): Script that fetches webpage content, extracts text, and uses the Llama 3.3 70B model to generate a concise summary. Supports command-line usage and works in both terminal and Jupyter environments.
- [`build_brochure.py`](./build_brochure.py): Script that fetches website content, identifies relevant company-related links (e.g., About, Careers), and generates a structured brochure in markdown format using the Llama 3.3 70B model. Ideal for marketing, documentation, or reference materials.
- [`ask_question.py`](./ask_question.py): A versatile script that allows users to ask questions to either IONOS's Llama 3.3 70B model (default) or a locally installed Ollama running Llama 3.2 (with `--local` flag). Features include interactive user input for questions and real-time streaming of model responses. Just run `python ask_question.py` or `python ask_question.py --local` to use.
- *[More scripts will be added as they are developed]*
