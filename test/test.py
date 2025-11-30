"""
Test Suite cho các services trong /root/btl_vdhd/services
Bao gồm: ArxivFetcher, GoogleAIHandler, MilvusHandler, Neo4jHandler
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import sys
import os

# Thêm root directory vào path để import được các modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.arxiv_model import ArxivPaper
from services.arxiv_fetcher import ArxivFetcher
from services.google_handler import GoogleAIHandler
from services.neo4j_handler import Neo4jHandler


# ============================================================================
# FIXTURES - Dữ liệu mẫu để dùng chung
# ============================================================================

@pytest.fixture
def sample_paper():
    """Tạo một ArxivPaper mẫu để test"""
    return ArxivPaper(
        paper_id="2401.12345",
        title="Advanced RAG Techniques for LLM Applications",
        summary="This paper explores novel retrieval-augmented generation methods.",
        authors=["John Doe", "Jane Smith"],
        categories=["cs.AI", "cs.LG"],
        pdf_url="https://arxiv.org/pdf/2401.12345.pdf",
        published_at=datetime(2024, 1, 15, 10, 30, 0)
    )


@pytest.fixture
def sample_extraction_data():
    """Dữ liệu trích xuất mẫu từ Google AI"""
    return {
        "main_topics": ["Natural Language Processing", "Machine Learning"],
        "technologies": ["Transformer", "RAG", "Vector Database"],
        "problems_solved": ["Hallucination", "Context Retrieval"],
        "verdict": "Novel approach to improving RAG accuracy."
    }


# ============================================================================
# TEST ARXIV FETCHER
# ============================================================================

class TestArxivFetcher:
    """Test suite cho ArxivFetcher service"""
    
    def test_init_default_params(self):
        """Test khởi tạo với tham số mặc định"""
        fetcher = ArxivFetcher()
        assert fetcher.max_results == 5
        assert fetcher.client is not None
    
    def test_init_custom_params(self):
        """Test khởi tạo với tham số tùy chỉnh"""
        fetcher = ArxivFetcher(max_results=10)
        assert fetcher.max_results == 10
    
    @patch('services.arxiv_fetcher.arxiv.Client')
    def test_fetch_latest_papers_success(self, mock_client, sample_paper):
        """Test fetch papers thành công"""
        # Mock arxiv result
        mock_result = Mock()
        mock_result.entry_id = "http://arxiv.org/abs/2401.12345"
        mock_result.title = sample_paper.title
        mock_result.summary = sample_paper.summary
        # Fix: Create proper author mocks with .name attribute
        mock_authors = []
        for name in sample_paper.authors:
            author_mock = Mock()
            author_mock.name = name
            mock_authors.append(author_mock)
        mock_result.authors = mock_authors
        mock_result.categories = sample_paper.categories
        mock_result.pdf_url = sample_paper.pdf_url
        mock_result.published = sample_paper.published_at
        
        # Mock client.results() để trả về mock_result
        mock_client_instance = Mock()
        mock_client_instance.results.return_value = [mock_result]
        mock_client.return_value = mock_client_instance
        
        fetcher = ArxivFetcher(max_results=1)
        results = fetcher.fetch_latest_papers("RAG")
        
        assert len(results) == 1
        assert results[0].paper_id == sample_paper.paper_id
        assert results[0].title == sample_paper.title
    
    @patch('services.arxiv_fetcher.arxiv.Client')
    def test_fetch_latest_papers_exception(self, mock_client):
        """Test xử lý exception khi fetch papers"""
        mock_client_instance = Mock()
        mock_client_instance.results.side_effect = Exception("Network error")
        mock_client.return_value = mock_client_instance
        
        fetcher = ArxivFetcher()
        results = fetcher.fetch_latest_papers("RAG")
        
        assert results == []
    
    @patch('services.arxiv_fetcher.arxiv.Client')
    def test_fetch_papers_clean_newlines(self, mock_client):
        """Test việc clean newlines trong title và summary"""
        mock_result = Mock()
        mock_result.entry_id = "http://arxiv.org/abs/2401.12345"
        mock_result.title = "Title with\nnewlines"
        mock_result.summary = "Summary\nwith\nmultiple\nnewlines"
        # Fix: Create proper author mock
        author_mock = Mock()
        author_mock.name = "Test Author"
        mock_result.authors = [author_mock]
        mock_result.categories = ["cs.AI"]
        mock_result.pdf_url = "https://arxiv.org/pdf/2401.12345.pdf"
        mock_result.published = datetime.now()
        
        mock_client_instance = Mock()
        mock_client_instance.results.return_value = [mock_result]
        mock_client.return_value = mock_client_instance
        
        fetcher = ArxivFetcher()
        results = fetcher.fetch_latest_papers("test")
        
        assert "\n" not in results[0].title
        assert "\n" not in results[0].summary


# ============================================================================
# TEST GOOGLE AI HANDLER
# ============================================================================

class TestGoogleAIHandler:
    """Test suite cho GoogleAIHandler service"""
    
    @patch('services.google_handler.genai.configure')
    @patch('services.google_handler.genai.GenerativeModel')
    def test_init(self, mock_model, mock_configure):
        """Test khởi tạo GoogleAIHandler"""
        handler = GoogleAIHandler()
        
        # Verify API key được configure
        mock_configure.assert_called_once()
        assert handler.embedding_model is not None
        assert handler.model is not None
        assert handler.writer_model is not None
    
    @patch('services.google_handler.genai.configure')
    @patch('services.google_handler.genai.GenerativeModel')
    @patch('services.google_handler.genai.embed_content')
    def test_get_embedding(self, mock_embed, mock_model, mock_configure):
        """Test tạo embedding vector"""
        mock_embed.return_value = {'embedding': [0.1, 0.2, 0.3]}
        
        handler = GoogleAIHandler()
        result = handler.get_embedding("test text")
        
        assert result == [0.1, 0.2, 0.3]
        mock_embed.assert_called_once()
    
    @patch('services.google_handler.genai.configure')
    @patch('services.google_handler.genai.GenerativeModel')
    def test_extract_knowledge_success(self, mock_model_class, mock_configure, sample_extraction_data):
        """Test trích xuất knowledge thành công"""
        # Mock response
        mock_response = Mock()
        mock_response.text = '{"main_topics": ["NLP"], "technologies": ["Transformer"], "problems_solved": ["Hallucination"], "verdict": "Good paper"}'
        
        mock_model_instance = Mock()
        mock_model_instance.generate_content.return_value = mock_response
        mock_model_class.return_value = mock_model_instance
        
        handler = GoogleAIHandler()
        result = handler.extract_knowledge("Test Title", "Test Summary")
        
        assert result is not None
        assert "main_topics" in result
        assert "technologies" in result
        assert "problems_solved" in result
        assert "verdict" in result
    
    @patch('services.google_handler.genai.configure')
    @patch('services.google_handler.genai.GenerativeModel')
    def test_extract_knowledge_exception(self, mock_model_class, mock_configure):
        """Test xử lý exception khi extract knowledge"""
        mock_model_instance = Mock()
        mock_model_instance.generate_content.side_effect = Exception("API Error")
        mock_model_class.return_value = mock_model_instance
        
        handler = GoogleAIHandler()
        result = handler.extract_knowledge("Test", "Test")
        
        assert result is None
    
    @patch('services.google_handler.genai.configure')
    @patch('services.google_handler.genai.GenerativeModel')
    def test_draft_facebook_post(self, mock_model_class, mock_configure):
        """Test viết Facebook post"""
        mock_response = Mock()
        mock_response.text = "🚀 Check out this amazing paper about RAG! #AI #ML"
        
        mock_writer_instance = Mock()
        mock_writer_instance.generate_content.return_value = mock_response
        
        # Mock để trả về 2 instances khác nhau (model và writer_model)
        mock_model_class.side_effect = [Mock(), mock_writer_instance]
        
        handler = GoogleAIHandler()
        result = handler.draft_facebook_post(
            "Test Paper",
            "Test Summary",
            ["Related Paper 1", "Related Paper 2"]
        )
        
        assert "🚀" in result
        assert len(result) > 0


# ============================================================================
# TEST NEO4J HANDLER
# ============================================================================

class TestNeo4jHandler:
    """Test suite cho Neo4jHandler service"""
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_init_success(self, mock_driver):
        """Test khởi tạo Neo4jHandler thành công"""
        mock_driver_instance = Mock()
        mock_driver_instance.verify_connectivity.return_value = None
        mock_driver.return_value = mock_driver_instance
        
        with patch.object(Neo4jHandler, 'create_indexes'):
            handler = Neo4jHandler()
            assert handler.driver is not None
            mock_driver_instance.verify_connectivity.assert_called_once()
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_init_connection_error(self, mock_driver):
        """Test xử lý lỗi khi không kết nối được Neo4j"""
        mock_driver.side_effect = Exception("Connection failed")
        
        # Không nên raise exception, chỉ print error
        handler = Neo4jHandler()
        # Handler vẫn được tạo nhưng driver có thể None
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_create_indexes(self, mock_driver):
        """Test tạo indexes và constraints"""
        mock_session = MagicMock()
        mock_driver_instance = Mock()
        # Fix: Use MagicMock for context manager support
        mock_driver_instance.session.return_value = MagicMock(__enter__=Mock(return_value=mock_session), __exit__=Mock())
        mock_driver_instance.verify_connectivity.return_value = None
        mock_driver.return_value = mock_driver_instance
        
        handler = Neo4jHandler()
        
        # Verify rằng session.run được gọi cho mỗi query
        assert mock_session.run.call_count >= 3
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_save_enriched_paper_with_data(self, mock_driver, sample_paper, sample_extraction_data):
        """Test lưu paper với enriched data"""
        mock_session = MagicMock()
        mock_driver_instance = Mock()
        # Fix: Use MagicMock for context manager support
        mock_driver_instance.session.return_value = MagicMock(__enter__=Mock(return_value=mock_session), __exit__=Mock())
        mock_driver_instance.verify_connectivity.return_value = None
        mock_driver.return_value = mock_driver_instance
        
        handler = Neo4jHandler()
        handler.save_enriched_paper(sample_paper, sample_extraction_data)
        
        # Verify session.run được gọi với đúng parameters
        assert mock_session.run.called
        call_args = mock_session.run.call_args
        assert call_args[1]['id'] == sample_paper.paper_id
        assert call_args[1]['title'] == sample_paper.title
        assert call_args[1]['technologies'] == sample_extraction_data['technologies']
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_save_enriched_paper_without_extraction(self, mock_driver, sample_paper):
        """Test lưu paper không có extraction data"""
        mock_session = MagicMock()
        mock_driver_instance = Mock()
        # Fix: Use MagicMock for context manager support
        mock_driver_instance.session.return_value = MagicMock(__enter__=Mock(return_value=mock_session), __exit__=Mock())
        mock_driver_instance.verify_connectivity.return_value = None
        mock_driver.return_value = mock_driver_instance
        
        handler = Neo4jHandler()
        handler.save_enriched_paper(sample_paper, None)
        
        # Verify vẫn lưu được với empty lists
        assert mock_session.run.called
        call_args = mock_session.run.call_args
        assert call_args[1]['technologies'] == []
        assert call_args[1]['topics'] == []
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_save_enriched_paper_exception(self, mock_driver, sample_paper):
        """Test xử lý exception khi lưu paper"""
        mock_session = MagicMock()
        mock_session.run.side_effect = Exception("Database error")
        mock_driver_instance = Mock()
        # Fix: Use MagicMock for context manager support
        mock_driver_instance.session.return_value = MagicMock(__enter__=Mock(return_value=mock_session), __exit__=Mock())
        mock_driver_instance.verify_connectivity.return_value = None
        mock_driver.return_value = mock_driver_instance
        
        handler = Neo4jHandler()
        # Không nên raise exception, chỉ print error
        handler.save_enriched_paper(sample_paper, None)
    
    @patch('services.neo4j_handler.GraphDatabase.driver')
    def test_close(self, mock_driver):
        """Test đóng connection"""
        mock_driver_instance = Mock()
        mock_driver.return_value = mock_driver_instance
        
        handler = Neo4jHandler()
        handler.close()
        
        mock_driver_instance.close.assert_called_once()


# ============================================================================
# TEST MILVUS HANDLER (Commented out - service file not found)
# ============================================================================

# NOTE: MilvusHandler tests are commented out because milvus_handler.py
# does not exist in the services directory. Uncomment when the service is added.

# class TestMilvusHandler:
#     """Test suite cho MilvusHandler service"""
#     
#     @patch('services.milvus_handler.connections.connect')
#     @patch('services.milvus_handler.utility.has_collection')
#     @patch('services.milvus_handler.Collection')
#     def test_init(self, mock_collection, mock_has_collection, mock_connect):
#         """Test khởi tạo MilvusHandler"""
#         mock_has_collection.return_value = True
#         mock_google = Mock()
#         
#         from services.milvus_handler import MilvusHandler
#         handler = MilvusHandler(mock_google)
#         
#         mock_connect.assert_called_once()
#         assert handler.google == mock_google
#     
#     @patch('services.milvus_handler.connections.connect')
#     @patch('services.milvus_handler.utility.has_collection')
#     @patch('services.milvus_handler.Collection')
#     def test_add_paper(self, mock_collection_class, mock_has_collection, mock_connect, sample_paper):
#         """Test thêm paper vào Milvus"""
#         mock_has_collection.return_value = True
#         mock_collection_instance = Mock()
#         mock_collection_class.return_value = mock_collection_instance
#         
#         mock_google = Mock()
#         mock_google.get_embedding.return_value = [0.1] * 768
#         
#         from services.milvus_handler import MilvusHandler
#         handler = MilvusHandler(mock_google)
#         handler.add_paper(sample_paper)
#         
#         # Verify embedding được tạo và insert được gọi
#         mock_google.get_embedding.assert_called_once()
#         mock_collection_instance.insert.assert_called_once()
#     
#     @patch('services.milvus_handler.connections.connect')
#     @patch('services.milvus_handler.utility.has_collection')
#     @patch('services.milvus_handler.Collection')
#     def test_search_similar(self, mock_collection_class, mock_has_collection, mock_connect):
#         """Test tìm kiếm similar papers"""
#         mock_has_collection.return_value = True
#         mock_collection_instance = Mock()
#         mock_collection_instance.search.return_value = [Mock()]
#         mock_collection_class.return_value = mock_collection_instance
#         
#         mock_google = Mock()
#         mock_google.get_embedding.return_value = [0.1] * 768
#         
#         from services.milvus_handler import MilvusHandler
#         handler = MilvusHandler(mock_google)
#         results = handler.search_similar("test query", top_k=3)
#         
#         # Verify search được gọi với đúng parameters
#         mock_google.get_embedding.assert_called_with("test query")
#         mock_collection_instance.search.assert_called_once()
#         assert len(results) > 0


# ============================================================================
# TEST INTEGRATION (Optional)
# ============================================================================

class TestIntegration:
    """Test tích hợp giữa các services"""
    
    def test_arxiv_paper_model(self, sample_paper):
        """Test ArxivPaper model"""
        assert sample_paper.paper_id == "2401.12345"
        assert len(sample_paper.authors) == 2
        
        # Test to_embedding_text method
        embedding_text = sample_paper.to_embedding_text()
        assert "Title:" in embedding_text
        assert "Abstract:" in embedding_text
        assert sample_paper.title in embedding_text


if __name__ == "__main__":
    # Chạy tests với pytest
    pytest.main([__file__, "-v", "--tb=short"])
