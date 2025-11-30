import math
import json
import os
import re
import mmh3
from collections import Counter
from typing import Dict, List

class BM25Encoder:
    def __init__(self, stats_file: str = "data/bm25_stats.json"):
        self.stats_file = stats_file
        self.k1 = 1.5
        self.b = 0.75
        self.doc_count = 0
        self.avgdl = 0
        self.doc_freqs = {} # {hash_id: count}
        self.total_len = 0
        
        self.load_stats()

    def load_stats(self):
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, 'r') as f:
                    data = json.load(f)
                    self.doc_count = data.get('doc_count', 0)
                    self.avgdl = data.get('avgdl', 0)
                    self.total_len = data.get('total_len', 0)
                    # Convert keys back to int (json stores keys as strings)
                    self.doc_freqs = {int(k): v for k, v in data.get('doc_freqs', {}).items()}
                print(f"📊 [BM25] Loaded stats: {self.doc_count} docs, avgdl={self.avgdl:.2f}")
            except Exception as e:
                print(f"⚠️ [BM25] Error loading stats: {e}")

    def save_stats(self):
        try:
            os.makedirs(os.path.dirname(self.stats_file), exist_ok=True)
            with open(self.stats_file, 'w') as f:
                json.dump({
                    'doc_count': self.doc_count,
                    'avgdl': self.avgdl,
                    'total_len': self.total_len,
                    'doc_freqs': self.doc_freqs
                }, f)
        except Exception as e:
            print(f"⚠️ [BM25] Error saving stats: {e}")

    def _tokenize(self, text: str) -> List[int]:
        """Tokenize and hash words to integers"""
        words = re.findall(r'\b\w{2,}\b', text.lower())
        # Hash to 32-bit unsigned int, limited to reasonable range for Sparse Vector
        # Milvus sparse vector indices must be < 2^32. 
        # Using a smaller range (e.g. 1M) can help with collision but mmh3 is fine.
        return [mmh3.hash(w, signed=False) for w in words]

    def fit(self, texts: List[str]):
        """Update stats with new documents"""
        for text in texts:
            tokens = self._tokenize(text)
            doc_len = len(tokens)
            self.total_len += doc_len
            self.doc_count += 1
            
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.doc_freqs[token] = self.doc_freqs.get(token, 0) + 1
        
        if self.doc_count > 0:
            self.avgdl = self.total_len / self.doc_count
        
        self.save_stats()

    def encode_documents(self, texts: List[str]) -> List[Dict[int, float]]:
        """Encode documents to Sparse Vectors (BM25 weighted)"""
        # Note: In a real pipeline, we might want to 'fit' on the document before encoding it
        # or fit on a batch. Here we assume fit() is called separately or we fit-on-the-fly.
        
        vectors = []
        for text in texts:
            tokens = self._tokenize(text)
            doc_len = len(tokens)
            tf = Counter(tokens)
            
            vector = {}
            for token, freq in tf.items():
                # IDF calculation
                # idf = log( (N - n(q) + 0.5) / (n(q) + 0.5) + 1 )
                n_q = self.doc_freqs.get(token, 0)
                idf = math.log(1 + (self.doc_count - n_q + 0.5) / (n_q + 0.5))
                
                # BM25 weight for document term
                # val = idf * (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * doc_len / avgdl))
                if self.avgdl == 0:
                    denom = freq + self.k1
                else:
                    denom = freq + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
                
                score = idf * (freq * (self.k1 + 1)) / denom
                vector[token] = float(score)
            
            vectors.append(vector)
        return vectors

    def encode_queries(self, texts: List[str]) -> List[Dict[int, float]]:
        """Encode queries to Sparse Vectors (BM25 weighted)"""
        # For queries, we usually just use term frequency or binary, 
        # but multiplying by IDF is also common for retrieval.
        # Standard BM25: Query terms are binary (or TF), Doc terms are TF-IDF-Normalized.
        # Dot product = Sum( q_i * d_i ).
        # If we put IDF in Document vector (as above), Query vector can be just TF.
        
        vectors = []
        for text in texts:
            tokens = self._tokenize(text)
            tf = Counter(tokens)
            vector = {}
            for token, freq in tf.items():
                vector[token] = float(freq) # Simple TF for query
            vectors.append(vector)
        return vectors
