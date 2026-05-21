"""
Tests for main application endpoints.
"""
import pytest


def test_root_endpoint(client):
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "status" in data
    assert data["status"] == "healthy"


def test_root_returns_dict(client):
    """Test that root endpoint returns a dictionary"""
    response = client.get("/")
    assert isinstance(response.json(), dict)
    assert "message" in response.json()


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "environment" in data
    assert "debug" in data

