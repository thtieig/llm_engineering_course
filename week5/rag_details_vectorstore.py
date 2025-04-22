import os
import numpy as np
from langchain_chroma import Chroma
import plotly.graph_objects as go
import plotly.express as px
from sklearn.manifold import TSNE
import time # Added to time the t-SNE calculations

# Load the vector store
db_name = "ionos_products_vector_db"  # Make sure this matches the db_name in rag_gen_vectorstore.py
persist_directory = db_name # Define persist directory explicitly

# Check if the directory exists
if not os.path.exists(persist_directory):
    print(f"Error: Persistence directory '{persist_directory}' not found.")
    print("Please ensure the vector store has been created correctly.")
    exit() # Exit if the directory doesn't exist

try:
    vectorstore = Chroma(persist_directory=persist_directory)
except Exception as e:
    print(f"Error loading Chroma database from '{persist_directory}': {e}")
    print("Please check the database integrity and permissions.")
    exit()


# Let's investigate the vectors
collection = vectorstore._collection
count = collection.count()

if count == 0:
    print("Error: The vector store is empty. No data to visualize.")
    exit()

try:
    sample_embedding = collection.get(limit=1, include=["embeddings"])["embeddings"][0]
    dimensions = len(sample_embedding)
    print(f"There are {count:,} vectors with {dimensions:,} dimensions in the vector store")

    # Prework (fetch all data needed)
    print("Fetching data from the vector store...")
    result = collection.get(include=['embeddings', 'documents', 'metadatas'])
    vectors = np.array(result['embeddings'])
    documents = result['documents']
    metadatas = result['metadatas']

    # Handle potential missing 'doc_type' in metadata
    doc_types = []
    for i, meta in enumerate(metadatas):
        if meta and 'doc_type' in meta:
            doc_types.append(meta['doc_type'])
        else:
            # Assign a default type or use index if 'doc_type' is missing
            doc_types.append(f'Unknown_Type_{i}')
            # print(f"Warning: Metadata for document index {i} is missing 'doc_type'. Assigning default.")

    # Check if we have enough data points for t-SNE
    if count <= 1:
        print(f"Error: Only {count} vector(s) found. t-SNE requires more data points.")
        exit()

    # Get unique doc_types
    unique_doc_types = sorted(list(set(doc_types))) # Sort for consistent colour assignment

except Exception as e:
    print(f"Error accessing data in the collection: {e}")
    exit()

# --- 2D Visualization ---
print("\nCalculating t-SNE for 2D visualization...")
start_time_2d = time.time()
tsne_2d = TSNE(n_components=2, random_state=42, perplexity=min(30, count - 1)) # Adjust perplexity if needed
reduced_vectors_2d = tsne_2d.fit_transform(vectors)
end_time_2d = time.time()
print(f"2D t-SNE calculation took {end_time_2d - start_time_2d:.2f} seconds.")

# Create the 2D scatter plot
fig_2d = go.Figure()
palette = px.colors.qualitative.Plotly # Define the palette

for i, doc_type in enumerate(unique_doc_types):
    mask = np.array([t == doc_type for t in doc_types])
    marker_color = palette[i % len(palette)] # Cycle through colours
    fig_2d.add_trace(go.Scatter(
        x=reduced_vectors_2d[mask, 0],
        y=reduced_vectors_2d[mask, 1],
        mode='markers',
        name=doc_type,
        marker=dict(size=5, color=marker_color, opacity=0.8),
        text=[f"Type: {t}<br>Source: {m.get('source', 'N/A') if m else 'N/A'}<br>Text: {d[:100]}..."
              for t, d, m in zip(np.array(doc_types)[mask], np.array(documents)[mask], np.array(metadatas)[mask])],
        hoverinfo='text'
    ))

info_text = f"There are {count:,} vectors ({dimensions:,} dimensions) reduced to 2D"
fig_2d.update_layout(
    title=f'2D Chroma Vector Store Visualization (t-SNE)<br>{info_text}',
    xaxis_title='t-SNE Dimension 1',
    yaxis_title='t-SNE Dimension 2',
    width=1200, # Adjusted size slightly
    height=800,
    legend_title_text='Document Types',
    margin=dict(r=20, b=10, l=10, t=60)
)

print("Displaying 2D plot...")
fig_2d.show()

# --- 3D Visualization ---
print("\nCalculating t-SNE for 3D visualization (this might take longer)...")
start_time_3d = time.time()
# Ensure perplexity is less than the number of samples
perplexity_3d = min(30, count - 1)
if perplexity_3d <= 0:
     print(f"Warning: Cannot run t-SNE with perplexity {perplexity_3d}. Skipping 3D plot.")
else:
    tsne_3d = TSNE(n_components=3, random_state=42, perplexity=perplexity_3d)
    reduced_vectors_3d = tsne_3d.fit_transform(vectors)
    end_time_3d = time.time()
    print(f"3D t-SNE calculation took {end_time_3d - start_time_3d:.2f} seconds.")

    # Create the 3D scatter plot
    fig_3d = go.Figure()
    # Reuse the same palette

    for i, doc_type in enumerate(unique_doc_types):
        mask = np.array([t == doc_type for t in doc_types])
        marker_color = palette[i % len(palette)] # Cycle through colours
        fig_3d.add_trace(go.Scatter3d( # Use Scatter3d
            x=reduced_vectors_3d[mask, 0], # Dimension 1
            y=reduced_vectors_3d[mask, 1], # Dimension 2
            z=reduced_vectors_3d[mask, 2], # Dimension 3 <<-- The new dimension
            mode='markers',
            name=doc_type,
            marker=dict(size=4, color=marker_color, opacity=0.8), # Slightly smaller markers often look better in 3D
            text=[f"Type: {t}<br>Source: {m.get('source', 'N/A') if m else 'N/A'}<br>Text: {d[:100]}..."
                  for t, d, m in zip(np.array(doc_types)[mask], np.array(documents)[mask], np.array(metadatas)[mask])],
            hoverinfo='text'
        ))

    info_text_3d = f"There are {count:,} vectors ({dimensions:,} dimensions) reduced to 3D"
    fig_3d.update_layout(
        title=f'3D Chroma Vector Store Visualization (t-SNE)<br>{info_text_3d}',
        # For 3D plots, axis titles are within 'scene'
        scene=dict(
            xaxis_title='t-SNE Dimension 1',
            yaxis_title='t-SNE Dimension 2',
            zaxis_title='t-SNE Dimension 3'
        ),
        width=1200, # Adjusted size slightly
        height=800,
        legend_title_text='Document Types',
        margin=dict(r=20, b=10, l=10, t=60) # Keep margins reasonable
    )

    print("Displaying 3D plot...")
    fig_3d.show()
