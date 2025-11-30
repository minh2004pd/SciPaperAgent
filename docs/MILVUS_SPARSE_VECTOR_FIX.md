# 🔧 Hướng dẫn fix lỗi Milvus Sparse Vector

## ❌ Vấn đề

Milvus 2.3.0 **không hỗ trợ đầy đủ** `SPARSE_FLOAT_VECTOR` datatype và hybrid search như các phiên bản mới hơn (2.4+).

Lỗi: `<MilvusException: (code=0, message=%!s(<nil>) is not supported now)>`

## ✅ Giải pháp

### Option 1: Upgrade Milvus (Khuyến nghị)

Nâng cấp lên Milvus 2.4+ để có hybrid search đầy đủ:

```yaml
# docker-compose.yml
milvus:
  container_name: milvus-standalone
  image: milvusdb/milvus:v2.4.0  # Thay đổi từ v2.3.0
```

**Sau đó:**
```bash
docker-compose down
docker-compose up -d milvus
```

### Option 2: Chỉ dùng Dense Vector (Hiện tại)

Đơn giản hóa để chỉ dùng semantic search với Google Embeddings:

**File cần sửa:** `/root/btl_vdhd/services/milvus_handler.py`

Xóa collection cũ và tạo lại:
```bash
# Vào Attu UI: http://localhost:8000
# Hoặc dùng Python:
python -c "from pymilvus import connections, utility; connections.connect('default', host='localhost', port='19530'); utility.drop_collection('arxiv_papers_google_v1')"
```

### Option 3: Hybrid Search ở Application Layer

Implement BM25 scoring trong Python thay vì Milvus:

1. **Milvus**: Chỉ lưu dense vectors (semantic)
2. **Python**: Tính BM25 score cho keyword matching
3. **Combine**: Merge kết quả từ cả 2 với weighted scoring

## 🎯 Khuyến nghị

**Cho production**: Upgrade lên Milvus 2.4+ để có:
- ✅ Native sparse vector support
- ✅ Hybrid search built-in
- ✅ Better performance
- ✅ More features

**Cho development hiện tại**: Dùng dense vector only (đơn giản, ổn định)

## 📝 Code mẫu - Dense Vector Only

```python
# Simplified schema
fields = [
    FieldSchema(name="paper_id", dtype=DataType.VARCHAR, max_length=128, is_primary=True),
    FieldSchema(name="title", dtype=DataType.VARCHAR, max_length=1024),
    FieldSchema(name="url", dtype=DataType.VARCHAR, max_length=512),
    FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=768)
]

# Simple insert
data = [
    [paper.paper_id],
    [paper.title],
    [paper.pdf_url],
    [embedding_vector]
]

# Simple search
results = collection.search(
    data=[query_vector],
    anns_field="embedding",
    param={"metric_type": "L2", "params": {"nprobe": 10}},
    limit=top_k
)
```

## 🔗 References

- [Milvus 2.4 Release Notes](https://milvus.io/docs/release_notes.md)
- [Sparse Vector Support](https://milvus.io/docs/sparse_vector.md)
- [Hybrid Search Guide](https://milvus.io/docs/hybrid_search.md)
