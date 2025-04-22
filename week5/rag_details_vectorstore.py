import os
import numpy as np
from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import CharacterTextSplitter
from langchain_chroma import Chroma
from dotenv import load_dotenv
import plotly.graph_objects as go
from sklearn.manifold import TSNE
import seaborn as sns

# Load the vector store
db_name = "ionos_products_vector_db"  # Make sure this matches the db_name in rag_gen_vectorstore.py
vectorstore = Chroma(persist_directory=db_name)

# Let's investigate the vectors
collection = vectorstore._collection
count = collection.count()

sample_embedding = collection.get(limit=1, include=["embeddings"])["embeddings"][0]
dimensions = len(sample_embedding)
print(f"There are {count:,} vectors with {dimensions:,} dimensions in the vector store")

# Prework (with thanks to Jon R for identifying and fixing a bug in this!)
result = collection.get(include=['embeddings', 'documents', 'metadatas'])
vectors = np.array(result['embeddings'])
documents = result['documents']
metadatas = result['metadatas']
doc_types = [metadata['doc_type'] for metadata in metadatas]

# Get unique doc_types
unique_doc_types = list(set(doc_types))

# Create a dictionary to map doc_types to colors
palette = sns.color_palette('husl', len(unique_doc_types))
colors_dict = {t: palette[i] for i, t in enumerate(unique_doc_types)}

# Create a list of colors
colors = [colors_dict[t] for t in doc_types]

# We humans find it easier to visalize things in 2D!
# Reduce the dimensionality of the vectors to 2D using t-SNE
# (t-distributed stochastic neighbor embedding)
tsne = TSNE(n_components=2, random_state=42)
reduced_vectors = tsne.fit_transform(vectors)

# Create the 2D scatter plot
fig = go.Figure()

for i, doc_type in enumerate(unique_doc_types):
    mask = np.array([t == doc_type for t in doc_types])
    fig.add_trace(go.Scatter(
        x=reduced_vectors[mask, 0],
        y=reduced_vectors[mask, 1],
        mode='markers',
        name=doc_type,
        marker=dict(size=5, color=palette[i], opacity=0.8),
        text=[f"Type: {t}<br>Text: {d[:100]}..." for t, d in zip(np.array(doc_types)[mask], np.array(documents)[mask])],
        hoverinfo='text'
    ))

fig.update_layout(
    title='2D Chroma Vector Store Visualization',
    scene=dict(xaxis_title='x',yaxis_title='y'),
    width=800,
    height=600,
    margin=dict(r=20, b=10, l=10, t=40)
)

fig.show()
