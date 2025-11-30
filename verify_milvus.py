from pymilvus import connections, Collection, utility
from configs.base_config import Config

def verify_milvus():
    print(f"🔌 Connecting to Milvus at {Config.MILVUS_HOST}:{Config.MILVUS_PORT}...")
    connections.connect("default", host=Config.MILVUS_HOST, port=Config.MILVUS_PORT)
    
    collection_name = Config.MILVUS_COLLECTION
    print(f"🔍 Checking collection: {collection_name}")
    
    if not utility.has_collection(collection_name):
        print(f"❌ Collection '{collection_name}' does not exist!")
        return
        
    col = Collection(collection_name)
    
    # Force flush to ensure data is visible
    print("🔄 Flushing collection...")
    col.flush()
    col.load() # Load collection to memory for search/query
    
    count = col.num_entities
    print(f"📊 Total entities in collection: {count}")
    
    if count > 0:
        print("✅ Data exists!")
        # Peek at one item
        res = col.query(expr="", limit=1, output_fields=["paper_id", "title"])
        print(f"📄 Sample data: {res}")
    else:
        print("⚠️ Collection is empty!")

if __name__ == "__main__":
    verify_milvus()
