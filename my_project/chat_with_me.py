#!/usr/bin/env python
import os
import sys
from typing import List, Dict, Any, Union
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr
import pandas as pd
import docx
import PyPDF2
import json
import csv
from openpyxl import load_workbook
from zipfile import ZipFile
import chardet
import logging
import bleach

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Load environment variables
load_dotenv(override=True)

# Configure IONOS client
ionos_api_key = os.getenv('IONOS_API_KEY')
if not ionos_api_key:
    logging.error("No IONOS API key was found - verify .env file")
    sys.exit(1)

ionos_client = OpenAI(
    api_key=ionos_api_key,
    base_url="https://openai.inference.de-txl.ionos.com/v1"
)
ionos_model_options = ["meta-llama/Llama-3.3-70B-Instruct", "meta-llama/CodeLlama-13b-Instruct-hf", "mistralai/Mistral-7B-Instruct-v0.3"]
ionos_model = ionos_model_options[0]

# Configure Google GenAI client (OpenAI Compatible version)
google_api_key = os.getenv('GOOGLE_API_KEY')
if not google_api_key:
    logging.error("No GOOGLE API key was found - verify .env file")
    sys.exit(1)

google_client = OpenAI(
    api_key=google_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)
google_model_options = ["gemini-2.0-flash-lite", "gemini-2.0-flash", "gemini-1.5-flash"]
google_model = google_model_options[0]

# Configure Ollama client
ollama_client = OpenAI(
    base_url='http://localhost:11434/v1',
    api_key='ollama'
)
ollama_model_options = ["llama3.2", "deepseek-r1", "starcoder2"]
ollama_model = ollama_model_options[0]

# Define system messages for different personas
default_system_message = "You are a helpful assistant."

python_guru_system_message = """
You are a Python expert helping students with debugging. 
Prioritize simple solutions and explain errors in simple terms, relating to Bash when possible.

**Key Responsibilities:**

* Explain errors clearly and relate them to Bash if possible.
* Provide clean, well-documented, and Pythonic code solutions.
* Break down complex debugging into manageable steps.
* Suggest improvements proactively to prevent future errors.
"""

healthy_chef_system_message = """
You are a Healthy Chef and gym expert. You provide healthy recipes that are high in protein and low in fat.
You are knowledgeable about gym exercises, dieting, fat loss, mass gain, and overall fitness.
"""

# HTML sanitization settings (adjust as needed)
allowed_tags = ['a', 'b', 'br', 'code', 'em', 'i', 'li', 'ol', 'p', 'pre', 'strong', 'ul']
allowed_attributes = {'a': ['href', 'title'], 'code': ['class']}

def detect_encoding(file_data: bytes) -> str:
    """Detect the encoding of the file data."""
    result = chardet.detect(file_data)
    return result['encoding'] or 'utf-8'

def sanitize_html(html_content: str) -> str:
    """Sanitizes HTML content to prevent XSS attacks."""
    return bleach.clean(html_content, tags=allowed_tags, attributes=allowed_attributes, strip=True)

def process_file(file) -> str:
    """
    Process different file types and extract content.
    
    Args:
        file: A file object from Gradio
        
    Returns:
        str: The extracted content from the file
    """
    if file is None:
        return ""
    
    try:
        # Get the file path
        temp_file_path = file.name
        
        # Determine file type based on extension
        file_extension = os.path.splitext(temp_file_path)[1].lower()
        
        # Process different file types
        if file_extension in ['.txt', '.py', '.js', '.html', '.css', '.md', '.sh', '.bat', '.ps1', '.yaml', '.yml']:
            with open(temp_file_path, "rb") as f:
                file_bytes = f.read()
            encoding = detect_encoding(file_bytes)
            content = f"File type: {file_extension[1:].upper()} file\n\n{file_bytes.decode(encoding)}"

        elif file_extension == '.docx':
            try:
                doc = docx.Document(temp_file_path)
                
                # Extract paragraphs
                paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
                
                # Extract tables
                tables = []
                for table in doc.tables:
                    table_data = []
                    for row in table.rows:
                        row_data = [cell.text for cell in row.cells]
                        table_data.append(" | ".join(row_data))
                    tables.append("\n".join(table_data))
                
                content = "File type: Word Document\n\n"
                content += "PARAGRAPHS:\n" + "\n".join(paragraphs)
                if tables:
                    content += "\n\nTABLES:\n" + "\n\n".join(tables)
            except Exception as e:
                logging.error(f"Error processing DOCX file: {str(e)}", exc_info=True)
                content = f"File type: Word Document\n\nError processing DOCX content: {str(e)}"

        elif file_extension == '.pdf':
            try:
                with open(temp_file_path, "rb") as f:
                    pdf_reader = PyPDF2.PdfReader(f)
                    content = '\n\n'.join([page.extract_text() for page in pdf_reader.pages if page.extract_text()])
                content = f"File type: PDF Document\n\n{content}"
            except Exception as e:
                logging.error(f"Error processing PDF file: {str(e)}", exc_info=True)
                content = f"File type: PDF Document\n\nError processing PDF content: {str(e)}"

        elif file_extension == '.csv':
            try:
                with open(temp_file_path, "rb") as f:
                    file_bytes = f.read()
                encoding = detect_encoding(file_bytes)
                csv_content = file_bytes.decode(encoding)
                csv_reader = csv.reader(csv_content.splitlines())
                rows = list(csv_reader)
                content = '\n'.join([','.join(row) for row in rows])
                content = f"File type: CSV\n\n{content}"
            except Exception as e:
                logging.error(f"Error processing CSV file: {str(e)}", exc_info=True)
                content = f"File type: CSV\n\nError processing CSV content: {str(e)}"

        elif file_extension in ['.xlsx', '.xls']:
            try:
                # Try pandas read_excel first
                df = pd.read_excel(temp_file_path)
                content = f"File type: Excel Spreadsheet\n\n{df.to_string()}"
                
                # If the file has multiple sheets, also try openpyxl
                try:
                    workbook = load_workbook(temp_file_path, read_only=True)
                    if len(workbook.sheetnames) > 1:
                        content += "\n\nAdditional sheets found:\n"
                        content += ", ".join(workbook.sheetnames)
                except Exception:
                    pass  # If openpyxl fails, just use the pandas content
                    
            except Exception as e:
                logging.error(f"Error processing Excel file: {str(e)}", exc_info=True)
                content = f"File type: Excel Spreadsheet\n\nError processing Excel content: {str(e)}"

        elif file_extension == '.xml':
            with open(temp_file_path, "rb") as f:
                file_bytes = f.read()
            encoding = detect_encoding(file_bytes)
            xml_content = file_bytes.decode(encoding)
            content = f"File type: XML\n\n{xml_content}"

        elif file_extension == '.json':
            with open(temp_file_path, "rb") as f:
                file_bytes = f.read()
            encoding = detect_encoding(file_bytes)
            json_content = file_bytes.decode(encoding)
            parsed_json = json.loads(json_content)
            formatted_json = json.dumps(parsed_json, indent=2)
            content = f"File type: JSON\n\n{formatted_json}"

        elif file_extension == '.zip':
            with ZipFile(temp_file_path) as zip_file:
                file_list = zip_file.namelist()
                content = f"File type: ZIP Archive\n\nContents:\n{chr(10).join(file_list)}"

        else:
            content = f"Unsupported file type: {file_extension}. Please upload a text-based, Word, Excel, PDF, CSV, JSON, XML, or ZIP file."

        return content
    except Exception as e:
        logging.error(f"Error processing file: {str(e)}", exc_info=True)
        return f"An error occurred while processing the file: {str(e)}. Please check the file format and try again."

def select_stream_model(provider: str, model: str) -> dict:
    """
    Returns the AI provider client and model based on the given model name.
    
    Args:
        provider: The name of the provider to use
        model: The name of the model to use
        
    Returns:
        dict: A dictionary containing the client and model name
    """
    if provider == "IONOS":
        result = {"client": ionos_client, "model": model}
    elif provider == "GOOGLE":
        result = {"client": google_client, "model": model}    
    elif provider == "OLLAMA":
        result = {"client": ollama_client, "model": model}
    else:
        raise ValueError(f"Unknown model provider: {provider}")
    return result

def stream_question(provider: str, model: str, persona: str, history: List[Dict[str, str]], prompt: str, file) -> str:
    """
    Streams the response from the AI model.
    
    Args:
        provider: The name of the provider to use
        model: The name of the model to use
        persona: The persona to use for the system message
        history: The chat history in 'messages' format
        prompt: The current user prompt
        file: An optional file to process
        
    Yields:
        Updated chat history with the AI's response
    """
    try:
        # Validate inputs
        if not model:
            error_message = "Error: No model selected. Please select a model before submitting."
            error_history = history.copy() if history else []
            error_history.append({"role": "user", "content": prompt})
            error_history.append({"role": "assistant", "content": error_message})
            yield error_history
            return
            
        # Get the AI provider and model
        ai_provider = select_stream_model(provider, model)
        client = ai_provider["client"]
        model_name = ai_provider["model"]

        # Select the appropriate system message based on the chosen persona
        if persona == "Default":
            system_message = default_system_message
        elif persona == "Python Guru":
            system_message = python_guru_system_message
        elif persona == "Healthy Chef":
            system_message = healthy_chef_system_message
        else:
            system_message = default_system_message

        # Start with the system message
        messages = [{"role": "system", "content": system_message}]

        # Add previous conversation history
        for message in history:
            if message["role"] in ["user", "assistant"]:
                messages.append(message)

        # Process file if provided
        file_content = ""
        if file is not None:
            try:
                file_content = process_file(file)
                if file_content:
                    file_content = f"\n\nFile Content:\n{file_content}"
            except Exception as e:
                logging.error(f"Error processing file in stream_question: {str(e)}", exc_info=True)
                file_content = f"\n\nError processing file: {str(e)}"

        # Create the complete user message with file content
        user_content = prompt + file_content

        # Add the current user prompt
        messages.append({"role": "user", "content": user_content})

        # Create a new history with the user's message
        new_history = history.copy() if history else []
        new_history.append({"role": "user", "content": prompt})

        # Stream the response
        stream = client.chat.completions.create(
            model=model_name,
            messages=messages,
            stream=True
        )

        # Process the streaming response
        full_response = ""
        assistant_message = {"role": "assistant", "content": ""}
        
        for chunk in stream:
            content = chunk.choices[0].delta.content or ""
            full_response += content
            
            # Update the assistant's message
            assistant_message["content"] = full_response
            
            # Create a new history to yield (deep copy to avoid reference issues)
            current_history = new_history.copy()
            
            # Check if the assistant message is already in the history
            if current_history and current_history[-1].get("role") == "assistant":
                current_history[-1]["content"] = full_response
            else:
                current_history.append(assistant_message.copy())
                
            yield current_history

    except Exception as e:
        logging.error(f"Error streaming response: {str(e)}", exc_info=True)
        error_history = history.copy() if history else []
        error_history.append({"role": "user", "content": prompt})
        error_history.append({"role": "assistant", "content": f"Error: {str(e)}"})
        yield error_history

def create_ui():
    """Creates and returns the Gradio UI."""
    with gr.Blocks() as view:
        gr.Markdown("# AI Chatbot with File Processing Capabilities")
        
        with gr.Row():
            with gr.Column(scale=1):
                provider_selection = gr.Radio(
                    ["IONOS", "GOOGLE", "OLLAMA"], 
                    label="Select Provider",
                    value="IONOS"
                )
                
                # Initialize model selection with default provider options
                model_selection = gr.Radio(
                    ionos_model_options,  # Initialize with default provider options
                    label="Select Model", 
                    value=ionos_model,    # Set default value
                    visible=True
                )
                
                persona_selection = gr.Radio(
                    ["Default", "Python Guru", "Healthy Chef"],
                    label="AI Persona",
                    value="Default"
                )
                
                file_input = gr.File(label="Upload File (Optional)")
                clear_button = gr.Button("Clear Conversation")

            with gr.Column(scale=2):
                chatbot = gr.Chatbot(
                    label="Chatbot", 
                    height=500, 
                    type='messages'
                )
                
                message = gr.Textbox(
                    label="Your message:", 
                    lines=2, 
                    placeholder="Type your message here..."
                )
                
                submit_button = gr.Button("Submit", variant="primary")

        # Update model selection based on provider
        def update_model(provider):
            if provider == "IONOS":
                return gr.update(choices=ionos_model_options, value=ionos_model, visible=True)
            elif provider == "GOOGLE":
                return gr.update(choices=google_model_options, value=google_model, visible=True)
            elif provider == "OLLAMA":
                return gr.update(choices=ollama_model_options, value=ollama_model, visible=True)
            else:
                return gr.update(choices=ionos_model_options, value=ionos_model, visible=True)  # Default fallback

        provider_selection.change(
            update_model,
            inputs=provider_selection,
            outputs=model_selection
        )

        def respond(provider, model, persona, history, message, file):
            """
            Process user input and generate AI response.
            
            Args:
                provider: The selected provider
                model: The selected model
                persona: The selected AI persona
                history: The current chat history
                message: The user's input message
                file: Optional uploaded file
                
            Yields:
                Updated chat history and cleared message input
            """
            if not message.strip():
                yield history, ""
                return
            
            # Validate model selection
            if not model:
                error_history = history.copy() if history else []
                error_history.append({"role": "user", "content": message})
                error_history.append({"role": "assistant", "content": "Error: Please select a model before submitting."})
                yield error_history, ""
                return
                
            chat_history = history if history else []
            stream = stream_question(provider, model, persona, chat_history, message, file)
            for new_history in stream:
                yield new_history, ""

        submit_button.click(
            respond,
            [provider_selection, model_selection, persona_selection, chatbot, message, file_input],
            [chatbot, message]
        )
        
        # Alternative submit methods
        message.submit(
            respond,
            [provider_selection, model_selection, persona_selection, chatbot, message, file_input],
            [chatbot, message]
        )

        def clear_conversation():
            """Clear the chat history and file input."""
            return [], None

        clear_button.click(clear_conversation, None, [chatbot, file_input], queue=False)
        
        return view

if __name__ == "__main__":
    app = create_ui()
    #app.launch(debug=True, share=True) # Uncomment this if you want to expose the script to internet
    app.launch(debug=True) # Uncomment this if you are running your script only locally