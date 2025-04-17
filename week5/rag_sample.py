# Imports
import os
import glob
import asyncio
import httpx
import numpy as np
import requests
from typing import List
from dotenv import load_dotenv

from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_chroma import Chroma

# Tokenizer for token counting
from tiktoken import get_encoding
tokenizer = get_encoding("cl100k_base")
MAX_TOKENS = 8191

def count_tokens(text: str) -> int:
    return len(tokenizer.encode(text))


# Load environment variables
load_dotenv(override=True)

# Constants
docs_folder = "ionos_docs"
db_name = "ionos_products_vector_db"
model_name = "BAAI/bge-large-en-v1.5"
endpoint = "https://openai.inference.de-txl.ionos.com/v1/embeddings"
api_token = os.getenv('IONOS_API_KEY')
chunk_size = 1000
chunk_overlap = 200


# Load all Markdown files from the docs folder
def load_documents():
    folders = glob.glob(docs_folder + "/*")
    documents = []
    for folder in folders:
        doc_type = os.path.basename(folder)
        loader = DirectoryLoader(
            folder,
            glob="**/*.md",
            loader_cls=TextLoader,
            loader_kwargs={'encoding': 'utf-8'}
        )
        folder_docs = loader.load()
        documents.extend([add_metadata(doc, doc_type) for doc in folder_docs])
    return documents


# Add doc_type metadata
def add_metadata(doc, doc_type):
    doc.metadata["doc_type"] = doc_type
    return doc


# Custom async embedding class using IONOS endpoint
class IONOSEmbeddings(Embeddings):
    def __init__(self, api_token: str, model_name: str, delay_between_batches: float = 1.0):
        self.api_token = api_token
        self.model_name = model_name
        self.endpoint = endpoint
        self.delay = delay_between_batches

    async def _embed_batch(self, batch: List[str], client: httpx.AsyncClient) -> List[List[float]]:
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }
        body = {
            "model": self.model_name,
            "input": batch
        }
        response = await client.post(self.endpoint, json=body, headers=headers)
        response.raise_for_status()
        result = response.json()
        return [item['embedding'] for item in result['data']]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        batch_size = 10

        async def run_batches():
            async with httpx.AsyncClient(timeout=60.0) as client:
                results = []
                for i in range(0, len(texts), batch_size):
                    batch = texts[i:i + batch_size]
                    try:
                        embeddings = await self._embed_batch(batch, client)
                        results.extend(embeddings)
                    except httpx.HTTPStatusError as e:
                        print(f"❌ Batch failed with {e.response.status_code}: {e}")
                        raise e
                    await asyncio.sleep(self.delay)
                return results

        return asyncio.run(run_batches())

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]


# Step 1: Load and split documents
documents = load_documents()
text_splitter = CharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
chunks = text_splitter.split_documents(documents)

print(f"Total number of chunks: {len(chunks)}")
print(f"Document types found: {set(doc.metadata['doc_type'] for doc in documents)}")


# Step 2: Filter chunks that are too large
valid_chunks = []
skipped_count = 0
for chunk in chunks:
    num_tokens = count_tokens(chunk.page_content)
    if num_tokens > MAX_TOKENS:
        print(f"⚠️ Skipping chunk with {num_tokens} tokens (limit is {MAX_TOKENS})")
        skipped_count += 1
    else:
        valid_chunks.append(chunk)

print(f"✔️ Using {len(valid_chunks)} valid chunks (skipped {skipped_count})")


# Step 3: Embed and store in Chroma
embeddings = IONOSEmbeddings(api_token, model_name, delay_between_batches=1.5)

# Delete old vector DB if it exists
if os.path.exists(db_name):
    Chroma(persist_directory=db_name, embedding_function=embeddings).delete_collection()

# Create and persist new vectorstore
vectorstore = Chroma.from_documents(
    documents=valid_chunks,
    embedding=embeddings,
    persist_directory=db_name
)

print(f"✅ Vectorstore created with {vectorstore._collection.count()} documents")

