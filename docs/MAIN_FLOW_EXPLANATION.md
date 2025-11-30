# 📖 Giải thích luồng hoạt động main.py

## 🎯 Tổng quan

File `main.py` là entry point của ứng dụng, thực hiện quy trình **tự động thu thập, phân tích và lưu trữ** các bài báo khoa học từ Arxiv vào hệ thống Knowledge Graph (Neo4j) và Vector Database (Milvus).

---

## 🔄 Luồng hoạt động chính

### 1️⃣ Khởi tạo Pipeline

```python
pipeline = DataIngestionPipeline()
```

**Điều gì xảy ra?**
- Khởi tạo 4 services chính:
  - ✅ **ArxivFetcher**: Tìm kiếm papers từ Arxiv API
  - ✅ **GoogleAIHandler**: Tạo embeddings và extract knowledge với Gemini
  - ✅ **Neo4jHandler**: Quản lý Knowledge Graph
  - ✅ **MilvusHandler**: Quản lý Vector Database

**Code trong `DataIngestionPipeline.__init__`:**
```python
self.arxiv = ArxivFetcher()
self.google = GoogleAIHandler()
self.neo4j = Neo4jHandler()
self.milvus = MilvusHandler(google_handler=self.google)
```

---

### 2️⃣ Định nghĩa Topics cần tìm kiếm

```python
topics = [
    "Graph RAG",
    "Multi-Agent Systems", 
    "Self-Correction LLM"
]
```

**Mục đích**: Tìm kiếm các bài báo mới nhất về các chủ đề AI/ML quan trọng.

---

### 3️⃣ Xử lý từng Topic

```python
for topic in topics:
    pipeline.run(topic=topic, max_papers=3)
```

**Với mỗi topic, pipeline thực hiện 5 bước:**

#### 📥 **Bước 1: Fetch Papers từ Arxiv**
```python
papers = self.arxiv.fetch_latest_papers(topic)
```

- Gọi Arxiv API với query = topic
- Lấy tối đa 3 papers mới nhất (theo `max_papers=3`)
- Sắp xếp theo ngày submit (mới nhất trước)
- Trả về list `ArxivPaper` objects

**Output mẫu:**
```
📥 [Arxiv] Đang tìm kiếm: 'Graph RAG'...
✅ [Arxiv] Đã lấy thành công 3 bài báo.
```

---

#### 🔍 **Bước 2: Check Existence (Tránh trùng lặp)**
```python
if self.neo4j.check_paper_exists(paper.paper_id):
    print("⏭️  Bài này đã tồn tại trong DB. Bỏ qua.")
    continue
```

**Tại sao quan trọng?**
- ✅ **Tiết kiệm chi phí**: Không gọi Google API cho papers đã có
- ✅ **Tăng hiệu năng**: Không insert duplicate vào DB
- ✅ **Idempotent**: Chạy nhiều lần không tạo duplicate data

---

#### 🧠 **Bước 3: Extract Knowledge với Google Gemini**
```python
knowledge = self.google.extract_knowledge(paper.title, paper.summary)
```

**Input**: Title + Abstract của paper

**Output**: JSON object với:
```json
{
  "main_topics": ["Natural Language Processing", "Machine Learning"],
  "technologies": ["Transformer", "RAG", "Vector Database"],
  "problems_solved": ["Hallucination", "Context Retrieval"],
  "verdict": "Novel approach to improving RAG accuracy."
}
```

**Công nghệ**: Google Gemini 2.0 Flash (model: `gemini-2.0-flash-exp`)

**Output mẫu:**
```
🧠 Đang phân tích ngữ nghĩa (Google Gemini)...
```

---

#### 🕸️ **Bước 4: Lưu vào Neo4j (Knowledge Graph)**
```python
self.neo4j.save_enriched_paper(paper, knowledge)
```

**Tạo các nodes và relationships:**

```cypher
// Paper node
(p:Paper {id, title, url, published, summary})

// Relationships
(p)-[:WROTE_BY]->(Author)
(p)-[:IN_CATEGORY]->(Category)
(p)-[:USES_METHOD]->(Technology)
(p)-[:DISCUSSES]->(Topic)
(p)-[:SOLVES]->(Problem)
```

**Ví dụ Graph:**
```
[Paper: "Graph RAG for LLMs"]
  ├─ WROTE_BY → [Author: "John Doe"]
  ├─ IN_CATEGORY → [Category: "cs.AI"]
  ├─ USES_METHOD → [Technology: "RAG"]
  ├─ DISCUSSES → [Topic: "NLP"]
  └─ SOLVES → [Problem: "Hallucination"]
```

**Output mẫu:**
```
🕸️ [Neo4j] Đã lưu Knowledge Graph: Advanced RAG Techniques...
```

---

#### 🔢 **Bước 5: Lưu vào Milvus (Vector Database)**
```python
self.milvus.add_paper(paper)
```

**Quy trình:**
1. Tạo embedding text: `f"Title: {title}. Abstract: {summary}"`
2. Gọi Google Embedding API → Vector 768 chiều
3. Insert vào Milvus collection với metadata

**Schema Milvus:**
```python
{
  "paper_id": "2401.12345",
  "embedding": [0.123, 0.456, ...],  # 768 dimensions
  "title": "Paper Title",
  "url": "https://arxiv.org/pdf/2401.12345.pdf"
}
```

**Mục đích**: Cho phép semantic search - tìm papers tương tự dựa trên nội dung

**Output mẫu:**
```
✅ [Milvus] Saved: Advanced RAG Techniques...
```

---

### 4️⃣ Kết thúc và Cleanup

```python
finally:
    pipeline.close()
```

**Cleanup:**
- Đóng Neo4j driver connection
- Giải phóng resources
- Đảm bảo graceful shutdown

---

## 📊 Luồng dữ liệu (Data Flow)

```mermaid
graph TD
    A[Start: main.py] --> B[Khởi tạo Pipeline]
    B --> C[Loop qua Topics]
    C --> D[Fetch Papers từ Arxiv]
    D --> E{Paper đã tồn tại?}
    E -->|Yes| F[Skip paper]
    E -->|No| G[Extract Knowledge - Gemini]
    G --> H[Save to Neo4j Graph]
    H --> I[Save to Milvus Vector]
    I --> J{Còn papers?}
    J -->|Yes| E
    J -->|No| K{Còn topics?}
    K -->|Yes| D
    K -->|No| L[Cleanup & Close]
    L --> M[End]
    F --> J
```

---

## 🎬 Ví dụ thực tế

### Input
```python
topics = ["Graph RAG"]
max_papers = 3
```

### Output Console
```
⚙️  Đang khởi động hệ thống xử lý...
🔌 [Neo4j] Kết nối thành công.
🔌 Kết nối Milvus tại localhost...

🚀 BẮT ĐẦU QUY TRÌNH XỬ LÝ CHỦ ĐỀ: 'Graph RAG'

📥 [Arxiv] Đang tìm kiếm: 'Graph RAG'...
✅ [Arxiv] Đã lấy thành công 3 bài báo.

📄 Đang xử lý: [2401.12345] Advanced RAG Techniques for LLM...
   🧠 Đang phân tích ngữ nghĩa (Google Gemini)...
   🕸️ [Neo4j] Đã lưu Knowledge Graph: Advanced RAG Techniques...
   ✅ [Milvus] Saved: Advanced RAG Techniques...
   ✅ Đã lưu vào cả Graph & Vector DB.

📄 Đang xử lý: [2401.67890] Graph-based Retrieval...
   ⏭️  Bài này đã tồn tại trong DB. Bỏ qua.

📄 Đang xử lý: [2401.11111] Multi-hop RAG...
   🧠 Đang phân tích ngữ nghĩa (Google Gemini)...
   🕸️ [Neo4j] Đã lưu Knowledge Graph: Multi-hop RAG...
   ✅ [Milvus] Saved: Multi-hop RAG...
   ✅ Đã lưu vào cả Graph & Vector DB.

✅ HOÀN TẤT! Đã thêm mới 2/3 bài trong 12.45s.
--------------------------------------------------
```

---

## 🔑 Điểm quan trọng

### ✅ Ưu điểm của thiết kế này

1. **Idempotent**: Chạy nhiều lần không tạo duplicate
2. **Fault-tolerant**: Lỗi ở 1 paper không crash toàn bộ
3. **Cost-efficient**: Check exists trước khi gọi API tốn phí
4. **Modular**: Mỗi service độc lập, dễ test và maintain
5. **Graceful shutdown**: Cleanup resources đúng cách

### ⚠️ Lưu ý

1. **Rate limiting**: Arxiv API có giới hạn requests
2. **API costs**: Google Gemini API tính phí theo usage
3. **Network errors**: Cần handle timeout và retry
4. **Data quality**: Gemini có thể trả về format không đúng

---

## 🛠️ Cách chạy

### Chạy toàn bộ pipeline
```bash
python main.py
```

### Chỉnh sửa topics
Edit file `main.py`:
```python
topics = [
    "Your Topic 1",
    "Your Topic 2"
]
```

### Chỉnh sửa số lượng papers
```python
pipeline.run(topic=topic, max_papers=10)  # Lấy 10 papers
```

---

## 📁 Files liên quan

- **`main.py`** - Entry point
- **`data/ds_pipeline.py`** - Pipeline logic
- **`services/arxiv_fetcher.py`** - Arxiv API client
- **`services/google_handler.py`** - Google AI integration
- **`services/neo4j_handler.py`** - Neo4j operations
- **`services/milvus_handler.py`** - Milvus operations
- **`models/arxiv_model.py`** - Data models

---

## 🎓 Kiến trúc tổng quan

```
main.py
  └─ DataIngestionPipeline
       ├─ ArxivFetcher (Arxiv API)
       ├─ GoogleAIHandler (Gemini API)
       ├─ Neo4jHandler (Knowledge Graph)
       └─ MilvusHandler (Vector Search)
```

**Pattern**: Dependency Injection Container đơn giản

**Benefits**:
- Dễ test (mock services)
- Loose coupling
- Single Responsibility Principle

---

## 🚀 Next Steps

Sau khi chạy pipeline, bạn có thể:

1. **Query Neo4j**: Tìm relationships giữa papers, authors, technologies
2. **Semantic Search**: Tìm papers tương tự trong Milvus
3. **Generate Posts**: Dùng Google AI để viết Facebook posts
4. **Visualize Graph**: Xem knowledge graph trong Neo4j Browser

---

Hy vọng giải thích này giúp bạn hiểu rõ luồng hoạt động của `main.py`! 🎉
