# Week 5: Retrieval-Augmented Generation (RAG)

This directory contains the scripts and materials developed during the fifth week of the "LLM Engineering: Master AI and Large Language Models" course. This week focused on mastering Retrieval-Augmented Generation (RAG) and building an AI knowledge-worker using RAG.

## Contents
- [`scrape_ionos_doc.py`](./scrape_ionos_doc.py): Script that scrapes IONOS Cloud Product User Guides and generates consolidated Markdown files per product. It also packages the resulting documentation into a zip archive.
- [`rag_sample.py`](./rag_sample.py): Script that demonstrates the use of Retrieval-Augmented Generation (RAG) for building an AI knowledge-worker. It loads documents from the `ionos_docs` directory, splits them into chunks, embeds the chunks using the IONOS endpoint, and stores the embeddings in a Chroma vectorstore.