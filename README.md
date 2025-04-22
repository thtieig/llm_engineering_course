# LLM Engineering Course Repository

This repository contains code and scripts developed as part of my journey through the "LLM Engineering: Master AI and Large Language Models" course on Udemy: [https://www.udemy.com/course/llm-engineering-master-ai-and-large-language-models](https://www.udemy.com/course/llm-engineering-master-ai-and-large-language-models).

**Important Note:** This repository is for educational purposes only. The code and scripts are intended to demonstrate concepts and techniques learned during the course. Some code may be directly from the course materials, generated using AI tools, or adapted from other publicly available resources.

## Repository Structure

This repository is organized by week, corresponding to the modules of the Udemy course. Each week's directory contains the scripts and related materials developed during that module.

## Getting Started

1.  Clone this repository:

    ```bash
    git clone [https://thtieig@bitbucket.org/thtieig/llm_engineering_course.git](https://thtieig@bitbucket.org/thtieig/llm_engineering_course.git)
    cd llm_engineering_course
    ```

2.  (Optional but recommended) Create a virtual environment:

    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  Install dependencies (if applicable):

    ```bash
    pip install -r requirements.txt 
    ```

    Make sure to navigate to the directory where your `requirements.txt` file is located before running this command.  

4.  Set up environment variables (if applicable):

    -   Create a `.env` file in the root directory.
    -   Add your API keys and other configuration variables.
    -   Example:

        ```
        IONOS_API_KEY=your_api_key_here
        ```

5.  Navigate to the week's directory and run the desired script:

    ```bash
    cd week1
    python ask_question.py
    ```

*NOTE: the file `generate_requirements.py` is a tool that I've been using to maintain up to date the file `requirements.txt`. It's completely outside the scopa of this exercise* 


## Contributing

As this is a personal learning repository, direct contributions are not expected. However, feel free to use the code and adapt it for your own projects.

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