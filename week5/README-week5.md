# Week 5: Retrieval-Augmented Generation (RAG)

This directory contains the scripts and materials developed during the fifth week of the "LLM Engineering: Master AI and Large Language Models" course. This week focused on mastering Retrieval-Augmented Generation (RAG) and building an AI knowledge-worker using RAG.

## Contents
* [`scrape_ionos_doc.py`](./scrape_ionos_doc.py): Scrapes IONOS Cloud Product User Guides - not fully tested - used to generate sample documentation for this exercise.
* [`rag_gen_vectorstore.py`](./rag_gen_vectorstore.py): Generates a Chroma vector store from IONOS product documents (destroy and re-create the db at each launch).
* [`rag_details_vectorstore.py`](./rag_details_vectorstore.py): Visualises the Chroma vector store content using t-SNE for 2D and 3D plotting.
* [`rag_chat.py`](./rag_chat.py): Runs a Gradio chat application using the IONOS LLM and local Chroma vector store.
