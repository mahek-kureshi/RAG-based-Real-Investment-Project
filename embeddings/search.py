# embeddings/search.py
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import pandas as pd

class VectorSearch:
    def __init__(self, index_path, csv_path):
        self.index = faiss.read_index(index_path)
        self.df = pd.read_csv(csv_path)
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
    def search(self, query, k=3):
        query_vector = self.model.encode([query])
        distances, indices = self.index.search(np.array(query_vector).astype('float32'), k)
        
        results = []
        for idx in indices[0]:
            if idx < len(self.df):
                row = self.df.iloc[idx]
                results.append(row['explanation_text'])
                
        return results