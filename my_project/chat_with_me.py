#!/usr/bin/env python
import os
import sys
from typing import List, Dict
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
import yaml
import threading
import signal


# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Load environment variables
load_dotenv(override=True)

def load_config(config_file="config.yaml"):
    """Loads configuration from a YAML file."""
    try:
        with open(config_file, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logging.error(f"Configuration file not found: {config_file}")
        sys.exit(1)
    except yaml.YAMLError as e:
        logging.error(f"Error parsing configuration file: {e}")
        sys.exit(1)

config = load_config()

def configure_ionos_client(config):
    """Configures the IONOS client."""
    api_key = os.getenv(config['api_key_env'])
    if not api_key:
        logging.error("No IONOS API key was found - verify .env file")
        sys.exit(1)
    return OpenAI(api_key=api_key, base_url=config['base_url'])

def configure_google_client(config):
    """Configures the Google client."""
    api_key = os.getenv(config['api_key_env'])
    if not api_key:
        logging.error("No GOOGLE API key was found - verify .env file")
        sys.exit(1)
    return OpenAI(api_key=api_key, base_url=config['base_url'])

def configure_ollama_client(config):
    """Configures the Ollama client."""
    return OpenAI(base_url=config['base_url'], api_key=config['api_key'])  # Ollama 'API key'

def get_persona_message(persona_name, config):
    """Retrieves the system message for a given persona."""
    persona_messages = config['personas']
    if persona_name in persona_messages:
        return persona_messages[persona_name]
    else:
        return persona_messages['Default']  # Default persona

def detect_encoding(file_data: bytes) -> str:
    """Detect the encoding of the file data."""
    result = chardet.detect(file_data)
    return result['encoding'] or 'utf-8'

def sanitize_html(html_content: str) -> str:
    """Sanitizes HTML content to prevent XSS attacks."""
    allowed_tags = config['html_sanitization']['allowed_tags']
    allowed_attributes = config['html_sanitization']['allowed_attributes']
    return bleach.clean(html_content, tags=allowed_tags, attributes=allowed_attributes, strip=True)

def process_file(file) -> str:
    """Process different file types and extract content."""
    if not file:
        return ""

    try:
        temp_file_path = file.name
        file_extension = os.path.splitext(temp_file_path)[1].lower()

        if file_extension in ['.txt', '.py', '.js', '.html', '.css', '.md', '.sh', '.bat', '.ps1', '.yaml', '.yml']:
            with open(temp_file_path, "rb") as f:
                file_bytes = f.read()
            encoding = detect_encoding(file_bytes)
            content = f"File type: {file_extension[1:].upper()} file\n\n{file_bytes.decode(encoding)}"

        elif file_extension == '.docx':
            try:
                doc = docx.Document(temp_file_path)
                paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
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
                df = pd.read_excel(temp_file_path)
                content = f"File type: Excel Spreadsheet\n\n{df.to_string()}"
                try:
                    workbook = load_workbook(temp_file_path, read_only=True)
                    if len(workbook.sheetnames) > 1:
                        content += "\n\nAdditional sheets found:\n"
                        content += ", ".join(workbook.sheetnames)
                except Exception:
                    pass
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

def process_files(files: List) -> str:
    """Processes a list of files and concatenates their content."""
    all_content = ""
    if files:
        for file in files:
            file_content = process_file(file)
            if file_content:
                all_content += file_content + "\n\n"
    return all_content

def select_stream_model(provider: str, model: str, config: dict) -> dict:
    """Selects and configures the AI provider client and model."""
    provider_config = config['providers'].get(provider)
    if not provider_config:
        raise ValueError(f"Unknown model provider: {provider}")

    if provider == "IONOS":
        client = configure_ionos_client(provider_config)
    elif provider == "GOOGLE":
        client = configure_google_client(provider_config)
    elif provider == "OLLAMA":
        client = configure_ollama_client(provider_config)
    else:
        raise ValueError(f"Unknown model provider: {provider}")
    return {"client": client, "model": model}

def stream_question(provider: str, model: str, persona: str, history: List[Dict[str, str]], prompt: str, files: List, config: dict, stop_event: threading.Event) -> str:
    """Streams the response from the AI model."""
    try:
        if not model:
            error_message = "Error: No model selected. Please select a model before submitting."
            error_history = history.copy() if history else []
            error_history.append({"role": "user", "content": prompt})
            error_history.append({"role": "assistant", "content": error_message})
            yield error_history
            return

        ai_provider = select_stream_model(provider, model, config)
        client = ai_provider["client"]
        model_name = ai_provider["model"]

        system_message = get_persona_message(persona, config)

        messages = [{"role": "system", "content": system_message}]

        for message in history:
            if message["role"] in ["user", "assistant"]:
                messages.append(message)

        files_content = ""
        if files:
            try:
                files_content = process_files(files)
                if files_content:
                    files_content = f"\n\nFile Content:\n{files_content}"
            except Exception as e:
                logging.error(f"Error processing files in stream_question: {str(e)}", exc_info=True)
                files_content = f"\n\nError processing files: {str(e)}"

        user_content = prompt + files_content

        messages.append({"role": "user", "content": user_content})

        new_history = history.copy() if history else []
        new_history.append({"role": "user", "content": prompt})

        stream = client.chat.completions.create(
            model=model_name,
            messages=messages,
            stream=True
        )

        full_response = ""
        assistant_message = {"role": "assistant", "content": ""}

        for chunk in stream:
            # Check if the stop flag is set
            if stop_event.is_set():
                logging.info("Stream interrupted by user.")
                break  # Exit the loop

            content = chunk.choices[0].delta.content or ""
            full_response += content

            assistant_message["content"] = full_response

            current_history = new_history.copy()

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
    """Creates and returns the Gradio UI with a modern, clean layout."""
    
    # Custom CSS for modern styling
    custom_css = """
    /* Global styling */
    :root {
        --primary-color: #2563eb;
        --secondary-color: #4b5563;
        --background-color: #f8fafc;
        --card-background: #ffffff;
        --text-color: #1e293b;
        --border-color: #e2e8f0;
        --border-radius: 0.5rem;
        --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }

    body {
        background-color: var(--background-color);
        color: var(--text-color);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
        margin: 0;
        padding: 0;
    }

    /* Container styling */
    .container {
        max-width: 1000px;
        margin: 0 auto;
        padding: 2rem 1rem;
    }

    /* Header styling */
    .header {
        margin-bottom: 2rem;
        text-align: center;
    }

    .header h1 {
        font-size: 2rem;
        font-weight: 700;
        color: var(--primary-color);
        margin-bottom: 0.5rem;
    }

    /* Main card styling */
    .card {
        background-color: var(--card-background);
        border-radius: var(--border-radius);
        box-shadow: var(--shadow);
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }

    /* Chat area styling */
    .chat-container {
        border-radius: var(--border-radius);
        background-color: var(--card-background);
        height: 500px !important;
        min-height: 500px !important;
        overflow-y: auto;
        margin-bottom: 1rem;
        box-shadow: var(--shadow);
        border: 1px solid var(--border-color);
    }

    /* Input area styling */
    .input-area {
        display: flex;
        flex-direction: column;
    }

    .input-container {
        display: flex;
        flex-direction: column;  /* Changed to column */
        gap: 0.75rem;
        margin-bottom: 1rem;
    }

    .input-container .textbox {
        flex: 1;
    }

    /* Controls styling */
    .settings-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }

    .settings-header h3 {
        margin: 0;
        font-size: 1.25rem;
        font-weight: 600;
    }

    .controls {
        display: flex;
        flex-wrap: wrap;
        gap: 1rem;
        margin-bottom: 1rem;
    }

    .control-group {
        flex: 1;
        min-width: 200px;
    }

    /* Button styling */
    .button-container {
        display: flex;
        justify-content: flex-end;
        gap: 0.75rem;
    }

    /* Responsive adjustments */
    @media (max-width: 768px) {
        .container {
            padding: 1rem;
        }

        .controls {
            flex-direction: column;
        }
    }

    /* Chatbot message styling */
    [data-testid="chatbot"] {
        min-height: 500px !important;
        height: 100% !important;
        box-shadow: none !important;
        border: none !important;
    }

    .message {
        padding: 0.75rem 1rem;
        margin-bottom: 0.75rem;
        border-radius: 0.5rem;
    }

    .user {
        background-color: #e0f2fe;
        align-self: flex-end;
    }

    .bot {
        background-color: #f1f5f9;
        align-self: flex-start;
    }

    /* Dropdown styling */
    select {
        width: 100%;
        padding: 0.5rem;
        border-radius: 0.375rem;
        border: 1px solid var(--border-color);
        background-color: white;

    }
    .rainbow-title {
        background: linear-gradient(to right, #ff0000, #ffa500, #ffff00, #008000, #0000ff, #4b0082, #ee82ee, #ff69b4, #ff00ff, #800080);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
    }
    """

    with gr.Blocks(css=custom_css) as view:
        # Create a shared stop event using threading.Event
        stop_event = threading.Event()

        with gr.Column(elem_classes="container"):
            # Header
            with gr.Column(elem_classes="header"):
                gr.Markdown("<span class='rainbow-title'>AI Chatbot</span>")
                gr.Markdown("Interact with AI models using multiple providers")

            # Main chat area
            with gr.Column(elem_classes="card"):
                # Chat display
                chatbot = gr.Chatbot(
                    elem_id="chatbot",
                    container=True,
                    height=500,
                    elem_classes="chat-container",
                    type='messages'
                )

                # Message input and send button
                with gr.Column(elem_classes="input-area"):
                    message = gr.Textbox(
                        placeholder="Type your message here...",
                        lines=2,
                        elem_classes="textbox",
                        label=""
                    )
                    file_input = gr.Files(label="Upload a file to process with your query (optional)")
                    with gr.Row():
                        submit_button = gr.Button("Send", variant="primary")
                        interrupt_button = gr.Button("Interrupt", variant="stop")

            # Settings and controls card
            with gr.Accordion("Settings", open=False):
                with gr.Column(elem_classes="card"):
                    with gr.Row(elem_classes="settings-header"):
                        gr.Markdown("### AI Model Settings")
                        clear_button = gr.Button("Clear Conversation", variant="secondary", size="sm")

                    with gr.Row(elem_classes="controls"):
                        with gr.Column(elem_classes="control-group"):
                            provider_selection = gr.Radio(
                                list(config['providers'].keys()),
                                label="Provider",
                                value=list(config['providers'].keys())[0]  # Default to the first provider
                            )

                        with gr.Column(elem_classes="control-group"):
                            model_selection = gr.Radio(
                                config['providers'][list(config['providers'].keys())[0]]['models'], # Default to the first provider's models
                                label="Model",
                                value=config['providers'][list(config['providers'].keys())[0]]['default_model'] # Default to the first provider's default model
                            )

                        with gr.Column(elem_classes="control-group"):
                            persona_selection = gr.Radio(
                                list(config['personas'].keys()),
                                label="AI Persona",
                                value="Default"
                            )

        # Update model selection based on provider
        def update_model(provider):
            if provider in config['providers']:
                return gr.update(choices=config['providers'][provider]['models'], value=config['providers'][provider]['default_model'], visible=True)
            else:
                return gr.update(choices=[], value=None, visible=True)  # No models if provider is unknown

        provider_selection.change(
            update_model,
            inputs=provider_selection,
            outputs=model_selection
        )

        def respond(provider, model, persona, history, message, files):
            """Process user input and generate AI response."""
            if not message.strip():
                return history, ""

            if not model:
                error_history = history.copy() if history else []
                error_history.append({"role": "user", "content": message})
                error_history.append({"role": "assistant", "content": "Error: Please select a model before submitting."})
                return error_history, ""

            # Clear the stop event before starting a new stream
            stop_event.clear()
            
            chat_history = history if history else []
            stream = stream_question(provider, model, persona, chat_history, message, files, config, stop_event)
            
            for new_history in stream:
                yield new_history, ""

        def interrupt():
            """Interrupt the ongoing stream by setting the stop event."""
            stop_event.set()
            return

        # Connect the UI elements to their handlers
        submit_button.click(
            respond,
            [provider_selection, model_selection, persona_selection, chatbot, message, file_input],
            [chatbot, message]
        )

        message.submit(
            respond,
            [provider_selection, model_selection, persona_selection, chatbot, message, file_input],
            [chatbot, message]
        )
        
        # Connect the interrupt button - no inputs or outputs needed
        interrupt_button.click(interrupt, [], [], queue=False)

        def clear_conversation():
            """Clear the chat history and file input."""
            return [], None

        clear_button.click(clear_conversation, None, [chatbot, file_input], queue=False)

        return view

if __name__ == "__main__":
    app = create_ui()
    #app.launch(debug=True, server_name="0.0.0.0", server_port=7860)
    #app.launch(debug=True, share=True) # Uncomment this if you want to expose the script to internet
    app.launch(debug=True) # Uncomment this if you are running your script only locally