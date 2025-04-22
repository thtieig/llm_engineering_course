# Imports
import os
import glob
import asyncio
import httpx
import numpy as np
import requests
from typing import List
from dotenv import load_dotenv
from tqdm import tqdm  # Progress bar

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
chunk_size = 1000      # Keep global - used for TextSplitter
chunk_overlap = 200   # Keep global - used for TextSplitter
batch_size = 150        # Keep global for easy tuning, but pass it to the class/function
delay_between_batches = 0.1 # Keep global for easy tuning, but pass it to the class/function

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
    def __init__(self, api_token: str, model_name: str, batch_size: int, delay_between_batches: float = 1.0):
        self.api_token = api_token
        self.model_name = model_name
        self.endpoint = endpoint
        self.batch_size = batch_size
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
        async def run_batches():
            async with httpx.AsyncClient(timeout=60.0) as client:
                results = []
                for i in range(0, len(texts), self.batch_size):
                    batch = texts[i:i + self.batch_size]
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


# Step 2: Filter chunks that are too large (no progress bar here)
valid_chunks = []
skipped_count = 0

for chunk in chunks:
    num_tokens = count_tokens(chunk.page_content)
    if num_tokens > MAX_TOKENS:
        skipped_count += 1
        print(f"⚠️ Skipping chunk with {num_tokens} tokens (limit is {MAX_TOKENS})")
    else:
        valid_chunks.append(chunk)

print(f"✔️ Using {len(valid_chunks)} valid chunks (skipped {skipped_count})")


# Step 3: Embed and store in Chroma (with progress bar)
embeddings = IONOSEmbeddings(
    api_token,
    model_name,
    batch_size=batch_size,
    delay_between_batches=delay_between_batches
)

texts = [chunk.page_content for chunk in valid_chunks]
metadatas = [chunk.metadata for chunk in valid_chunks]

# Progress bar around embedding
print("🔄 Embedding chunks...")
embedded_vectors = []

async def embed_with_progress(
    texts_to_embed: List[str],
    batch_size_arg: int,
    delay_arg: float
) -> List[List[float]]:
    all_embeddings = []
    async with httpx.AsyncClient(timeout=60.0) as client:
        for i in tqdm(range(0, len(texts_to_embed), batch_size_arg), desc="Embedding", unit="batch"):
            batch = texts_to_embed[i:i + batch_size_arg]
            try:
                body = {"model": model_name, "input": batch} # model_name can still be global here
                headers = {
                    "Authorization": f"Bearer {api_token}", # api_token can still be global here
                    "Content-Type": "application/json"
                }
                resp = await client.post(endpoint, json=body, headers=headers) # endpoint can still be global here
                resp.raise_for_status()
                results = resp.json()
                all_embeddings.extend([r["embedding"] for r in results["data"]])
            except Exception as e:
                print(f"❌ Error embedding batch {i // batch_size_arg}: {e}")
            await asyncio.sleep(delay_arg)
    return all_embeddings

embedded_vectors = asyncio.run(embed_with_progress(texts, batch_size, delay_between_batches))

# Clean up existing DB
if os.path.exists(db_name):
    Chroma(persist_directory=db_name, embedding_function=embeddings).delete_collection()

# Build the vectorstore manually
print("📦 Creating vectorstore...")
vectorstore = Chroma.from_documents(
    documents=valid_chunks,  # These already have metadata and text
    embedding=embeddings,
    persist_directory=db_name,
)

print(f"✅ Vectorstore created with {vectorstore._collection.count()} documents")


