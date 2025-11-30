"""
Pytest configuration file
Chứa các fixtures và settings chung cho toàn bộ test suite
"""

import pytest
import sys
import os

# Thêm root directory vào Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Pytest configuration
def pytest_configure(config):
    """Configure pytest với custom markers"""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )

# Shared fixtures có thể dùng cho nhiều test files
@pytest.fixture(scope="session")
def test_config():
    """Test configuration"""
    return {
        "test_mode": True,
        "mock_external_apis": True
    }
