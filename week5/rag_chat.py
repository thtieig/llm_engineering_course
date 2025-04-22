#!/usr/bin/env python3
"""
Standalone Gradio chat application using IONOS LLM and local Chroma vector store.
This script:
 1. Loads environment variables (including IONOS_API_KEY).
 2. Connects to an existing Chroma vector store at 'ionos_products_vector_db'.
 3. Configures LangChain with ChatOpenAI pointing to the IONOS endpoint.
 4. Uses OpenAIEmbeddings (via IONOS) for query embeddings.
 5. Builds a ConversationalRetrievalChain with memory and retriever.
 6. Launches a Gradio chat UI using Blocks API.

Usage:
    python rag_chat.py
"""
import os
from dotenv import load_dotenv
import gradio as gr
from langchain_openai import ChatOpenAI
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory


def main():
    # Load environment variables
    load_dotenv(override=True)
    api_key = os.getenv("IONOS_API_KEY")
    if not api_key:
        print("❌ Error: IONOS_API_KEY not set in environment.")
        return

    # Path to persisted Chroma vector store
    persist_directory = "ionos_products_vector_db"
    if not os.path.isdir(persist_directory):
        print(f"❌ Error: Persistence directory '{persist_directory}' not found.")
        print("Please ensure you have run the indexing script successfully.")
        return

    # Embedding function
    embeddings = OpenAIEmbeddings(
        model="BAAI/bge-large-en-v1.5",
        openai_api_key=api_key,
        openai_api_base="https://openai.inference.de-txl.ionos.com/v1"
    )

    # Load vector store
    try:
        vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings
        )
    except Exception as e:
        print(f"❌ Error loading Chroma database: {e}")
        return

    # Configure LLM
    llm = ChatOpenAI(
        temperature=0.7,
        model_name="meta-llama/Llama-3.3-70B-Instruct",
        base_url="https://openai.inference.de-txl.ionos.com/v1",
        api_key=api_key
    )

    # Conversation memory
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    # Retriever
    retriever = vectorstore.as_retriever(search_kwargs={"k": 25})

    # Conversational chain
    conversation_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory
    )

    # Chat handler
    def chat_fn(user_message, history):
        output = conversation_chain.invoke({"question": user_message})
        answer = output.get("answer", "[No answer returned]")
        history = history or []
        history.append((user_message, answer))
        return history, history

    # Build Gradio Blocks UI
    with gr.Blocks(title="IONOS-Powered Chatbot") as demo:
        gr.Markdown("### Ask questions about IONOS products and docs!")
        chatbot = gr.Chatbot()
        state = gr.State([])
        user_input = gr.Textbox(
            placeholder="Type your question and press Enter",
            show_label=False
        )
        user_input.submit(
            fn=chat_fn,
            inputs=[user_input, state],
            outputs=[chatbot, state]
        )

    print("🚀 Launching Gradio chat interface...")
    demo.launch(inbrowser=True)


if __name__ == "__main__":
    main()
