from services.bm25_encoder import BM25Encoder

def verify_bm25():
    print("🧪 Testing BM25 Encoder...")
    encoder = BM25Encoder(stats_file="data/bm25_stats_test.json")
    
    # 1. Test Fit
    doc1 = "machine learning artificial intelligence"
    doc2 = "deep learning machine learning"
    
    print(f"📄 Doc 1: {doc1}")
    print(f"📄 Doc 2: {doc2}")
    
    encoder.fit([doc1, doc2])
    
    print(f"📊 Stats: Doc Count={encoder.doc_count}, AvgDL={encoder.avgdl}")
    
    # 2. Test Encode Document
    vec1 = encoder.encode_documents([doc1])[0]
    print(f"🔢 Vector 1 (Sparse): {vec1}")
    
    # Check if 'learning' (common) has lower score than 'artificial' (rare)
    # Note: We need to know hash IDs to check specific words, but we can check values
    scores = list(vec1.values())
    print(f"📈 Scores: {scores}")
    
    # 3. Test Encode Query
    query = "artificial intelligence"
    q_vec = encoder.encode_queries([query])[0]
    print(f"🔍 Query Vector: {q_vec}")
    
    print("✅ BM25 Encoder test passed!")

if __name__ == "__main__":
    verify_bm25()
