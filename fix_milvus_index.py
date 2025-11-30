from services.milvus_handler import MilvusHandler
from services.google_handler import GoogleAIHandler

print("🔧 Initializing MilvusHandler to fix indexes...")
# Mock GoogleHandler since we only need to init Milvus
class MockGoogle:
    pass

mh = MilvusHandler(google_handler=MockGoogle())
print("✅ MilvusHandler initialized. Indexes should be fixed.")
