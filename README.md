# AI Scripts Repository

A collection of practical scripts for working with various AI models and APIs. This repository contains examples of how to interact with different generative AI services, process data, and build AI-powered applications.

## Overview

This repository serves as a practical reference for developers looking to implement AI capabilities in their projects. Each script demonstrates a specific use case or interaction pattern with AI services.

## Contents
- [`ask_question_http-requests.py`](./ask_question_http-requests.py): Script that demonstrates how to make HTTP requests to the IONOS API to interact with Llama 3.3 70B model for text generation.
- [`ask_question_openAI-mod.py`](./ask_question_openAI-mod.py): Script that demonstrates how to use OpenAI Python module with the IONOS API to interact with Llama 3.3 70B model for text generation.
- [`ask_local_ollama.py`](./ask_local_ollama.py): Similar to the previous scripts, but it uses a local installation of [Ollama](https://ollama.com/) with model Llama 3.2 to answer questions.  
- [`summarise_website.py`](./summarise_website.py): Script that fetches webpage content, extracts text, and uses the Llama 3.3 70B model to generate a concise summary. Supports command-line usage and works in both terminal and Jupyter environments.
- [`build_brochure.py`](./build_brochure.py): Script that fetches website content, identifies relevant company-related links (e.g., About, Careers), and generates a structured brochure in markdown format using the Llama 3.3 70B model. Ideal for marketing, documentation, or reference materials.
- [`ask_question.py`](./ask_question.py): A versatile script that allows users to ask questions to either IONOS's Llama 3.3 70B model (default) or a locally installed Ollama running Llama 3.2 (with `--local` flag). Features include interactive user input for questions and real-time streaming of model responses. Just run `python ask_question.py` or `python ask_question.py --local` to use.
- *[More scripts will be added as they are developed]*

## Requirements

Most scripts will require Python 3.7+ and various dependencies. Each script typically includes its required packages at the top of the file as imports. Common dependencies include:

- requests
- python-dotenv
- beautifulsoup4
- other AI-specific libraries

## Setup

1. Clone this repository:
   ```
   git clone https://thtieig@bitbucket.org/thtieig/llm_engineering_course.git
   cd llm_engineering_course
   ```

2. (Optional but recommended) Create a virtual environment to keep dependencies isolated:
   ```
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - Create a `.env` file in the root directory
   - Add your API keys and other configuration variables as needed
   - Example:
     ```
     IONOS_API_KEY=your_api_key_here
     ```

## Usage

Each script is standalone and can be run directly from the command line:

```
python script_name.py
```

Refer to the comments within each script for specific usage instructions and customization options.

## Adding New Scripts

When adding new scripts to this repository:
1. Add a brief description to the Contents section of this README
2. Include detailed comments in the script itself
3. Update requirements.txt if new dependencies are needed

## License

MIT License

Copyright (c) 2025 Chris

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

