# embeddings/build_index.py
import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import os

def build_vector_index(csv_path, index_path):
    df = pd.read_csv(csv_path)
    
    # Load Model
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Encode Explanations
    sentences = df['explanation_text'].tolist()
    embeddings = model.encode(sentences)
    
    # Build FAISS Index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings).astype('float32'))
    
    # Save
    faiss.write_index(index, index_path)
    print(f"Index built with {len(sentences)} records and saved to {index_path}")