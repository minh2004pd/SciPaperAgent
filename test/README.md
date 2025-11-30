# Test Suite Documentation

## Tổng quan

File `test.py` chứa comprehensive test suite cho tất cả các services trong dự án:
- ✅ **ArxivFetcher**: Test fetch papers từ Arxiv API
- ✅ **GoogleAIHandler**: Test embedding, knowledge extraction, và Facebook post generation
- ✅ **Neo4jHandler**: Test lưu trữ knowledge graph
- ✅ **MilvusHandler**: Test vector database operations

## Cài đặt

```bash
# Cài pytest và pytest-mock (nếu chưa có)
uv add pytest pytest-mock --dev
```

## Chạy Tests

### Chạy tất cả tests
```bash
# Từ thư mục root của project
uv run pytest test/test.py -v

# Hoặc từ thư mục test
cd test
uv run pytest test.py -v
```

### Chạy một test class cụ thể
```bash
# Test chỉ ArxivFetcher
uv run pytest test/test.py::TestArxivFetcher -v

# Test chỉ GoogleAIHandler
uv run pytest test/test.py::TestGoogleAIHandler -v

# Test chỉ Neo4jHandler
uv run pytest test/test.py::TestNeo4jHandler -v
```

### Chạy một test method cụ thể
```bash
uv run pytest test/test.py::TestArxivFetcher::test_fetch_latest_papers_success -v
```

### Xem coverage
```bash
# Cài coverage tool
uv add pytest-cov --dev

# Chạy với coverage report
uv run pytest test/test.py --cov=services --cov-report=html
```

## Cấu trúc Test

### 1. Fixtures
- `sample_paper`: ArxivPaper mẫu để test
- `sample_extraction_data`: Dữ liệu extraction mẫu từ Google AI

### 2. Test Classes

#### TestArxivFetcher
- ✅ `test_init_default_params`: Test khởi tạo với params mặc định
- ✅ `test_init_custom_params`: Test khởi tạo với params tùy chỉnh
- ✅ `test_fetch_latest_papers_success`: Test fetch papers thành công
- ✅ `test_fetch_latest_papers_exception`: Test xử lý exception
- ✅ `test_fetch_papers_clean_newlines`: Test clean newlines trong text

#### TestGoogleAIHandler
- ✅ `test_init`: Test khởi tạo handler
- ✅ `test_get_embedding`: Test tạo embedding vector
- ✅ `test_extract_knowledge_success`: Test extract knowledge thành công
- ✅ `test_extract_knowledge_exception`: Test xử lý exception
- ✅ `test_draft_facebook_post`: Test viết Facebook post

#### TestNeo4jHandler
- ✅ `test_init_success`: Test khởi tạo thành công
- ✅ `test_init_connection_error`: Test xử lý lỗi connection
- ✅ `test_create_indexes`: Test tạo indexes
- ✅ `test_save_enriched_paper_with_data`: Test lưu paper với data
- ✅ `test_save_enriched_paper_without_extraction`: Test lưu paper không có extraction
- ✅ `test_save_enriched_paper_exception`: Test xử lý exception
- ✅ `test_close`: Test đóng connection

#### TestMilvusHandler
- ✅ `test_init`: Test khởi tạo handler
- ✅ `test_add_paper`: Test thêm paper
- ✅ `test_search_similar`: Test tìm kiếm similar papers

## Mocking Strategy

Tests sử dụng `unittest.mock` và `pytest-mock` để mock các external dependencies:

### External APIs được mock:
- ✅ Arxiv API (`arxiv.Client`)
- ✅ Google Generative AI (`genai.configure`, `genai.GenerativeModel`, `genai.embed_content`)
- ✅ Neo4j Driver (`GraphDatabase.driver`)
- ✅ Milvus Connections (`connections.connect`, `Collection`)

### Lợi ích của mocking:
1. **Không cần services thật**: Tests chạy được mà không cần Neo4j, Milvus, hoặc API keys
2. **Nhanh**: Không phải chờ network requests
3. **Deterministic**: Kết quả test luôn nhất quán
4. **Isolated**: Test từng component độc lập

## Ví dụ Output

```
test/test.py::TestArxivFetcher::test_init_default_params PASSED
test/test.py::TestArxivFetcher::test_fetch_latest_papers_success PASSED
test/test.py::TestGoogleAIHandler::test_get_embedding PASSED
test/test.py::TestNeo4jHandler::test_save_enriched_paper_with_data PASSED
...

======================== 20 passed in 2.34s ========================
```

## Troubleshooting

### Import Errors
Nếu gặp lỗi import, đảm bảo:
```bash
# Chạy từ root directory
cd /root/btl_vdhd
uv run pytest test/test.py -v
```

### Mock Không Hoạt Động
Kiểm tra:
- Đường dẫn mock phải chính xác (ví dụ: `services.arxiv_fetcher.arxiv.Client`)
- Sử dụng `@patch` decorator đúng thứ tự (bottom-up)

### Thêm Tests Mới
1. Tạo test method mới trong class tương ứng
2. Sử dụng fixtures có sẵn hoặc tạo fixtures mới
3. Mock các dependencies cần thiết
4. Assert kết quả mong đợi

## Best Practices

1. ✅ **Mỗi test chỉ test một điều**: Tránh test quá nhiều logic trong một method
2. ✅ **Sử dụng descriptive names**: Tên test phải mô tả rõ ràng điều gì được test
3. ✅ **Test cả success và failure cases**: Đảm bảo error handling hoạt động đúng
4. ✅ **Mock external dependencies**: Không phụ thuộc vào services bên ngoài
5. ✅ **Keep tests independent**: Mỗi test phải chạy độc lập, không phụ thuộc vào test khác

## Continuous Integration

Để tích hợp vào CI/CD pipeline:

```yaml
# .github/workflows/test.yml
name: Run Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Install dependencies
        run: uv sync
      - name: Run tests
        run: uv run pytest test/test.py -v
```

## Tài liệu tham khảo

- [Pytest Documentation](https://docs.pytest.org/)
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html)
- [pytest-mock](https://pytest-mock.readthedocs.io/)
