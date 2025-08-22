"""
Basic API tests for RAGWorks
"""
import pytest
from fastapi.testclient import TestClient
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from api import app

client = TestClient(app)


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "ok" in data
    assert data["ok"] is True
    assert "vector_backend" in data


def test_query_endpoint_no_data():
    """Test query endpoint with no ingested data"""
    response = client.get("/query?q=test&top_k=1")
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert "answer" in data
    assert data["query"] == "test"


def test_query_endpoint_raw_mode():
    """Test query endpoint in raw mode"""
    response = client.get("/query?q=test&top_k=1&raw=true")
    assert response.status_code == 200
    data = response.json()
    assert "query" in data
    assert "contexts" in data
    assert data["query"] == "test"


def test_openapi_docs():
    """Test that OpenAPI docs are accessible"""
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_json():
    """Test that OpenAPI JSON is accessible"""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "info" in data
