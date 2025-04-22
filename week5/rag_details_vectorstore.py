import os
import numpy as np
from langchain_chroma import Chroma
import plotly.graph_objects as go
import plotly.express as px
from sklearn.manifold import TSNE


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

# We humans find it easier to visalize things in 2D!
# Reduce the dimensionality of the vectors to 2D using t-SNE
# (t-distributed stochastic neighbor embedding)
tsne = TSNE(n_components=2, random_state=42)
reduced_vectors = tsne.fit_transform(vectors)

# Create the 2D scatter plot
fig = go.Figure()

# Define the palette outside the loop
palette = px.colors.qualitative.Plotly # Or try px.colors.qualitative.G10, px.colors.qualitative.T10, etc.

for i, doc_type in enumerate(unique_doc_types):
    mask = np.array([t == doc_type for t in doc_types])
    # Select colour from the palette, cycling if needed
    marker_color = palette[i % len(palette)]
    fig.add_trace(go.Scatter(
        x=reduced_vectors[mask, 0],
        y=reduced_vectors[mask, 1],
        mode='markers',
        name=doc_type,
        # Use the selected colour
        marker=dict(size=5, color=marker_color, opacity=0.8),
        text=[f"Type: {t}<br>Text: {d[:100]}..." for t, d in zip(np.array(doc_types)[mask], np.array(documents)[mask])],
        hoverinfo='text'
    ))


# Construct the information string first
info_text = f"There are {count:,} vectors with {dimensions:,} dimensions in the vector store"

fig.update_layout(
    # Add the info_text to the title, using <br> for a line break
    title=f'2D Chroma Vector Store Visualization<br>{info_text}',
    # scene is not applicable for 2D plots, let's use xaxis/yaxis directly
    xaxis_title='t-SNE Dimension 1',
    yaxis_title='t-SNE Dimension 2',
    width=1600,
    height=1200,
    margin=dict(r=20, b=10, l=10, t=60)
)


fig.show()
