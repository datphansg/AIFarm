"""
Tests for farm management routes.
"""
import pytest
from models.farm import Farm
from conftest import TestingSessionLocal


def test_get_farms_empty(client):
    """Test getting farms when database is empty"""
    response = client.get("/api/v1/farms/")
    assert response.status_code == 200
    assert response.json() == []


def test_get_farms_returns_list(client):
    """Test that get_farms endpoint returns a list"""
    response = client.get("/api/v1/farms/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_farm(client):
    """Test creating a new farm"""
    farm_data = {
        "name": "Test Farm",
        "location": "Hà Nội",
        "total_chicken": 1000,
        "manager_name": "Nguyễn Văn A",
        "description": "Test farm description"
    }
    response = client.post("/api/v1/farms/", json=farm_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Farm"
    assert data["location"] == "Hà Nội"
    assert "id" in data
    assert "created_at" in data


def test_get_farm_by_id(client):
    """Test getting a specific farm"""
    # Create farm first
    farm_data = {
        "name": "Test Farm",
        "location": "Hà Nội",
        "total_chicken": 1000,
        "manager_name": "Nguyễn Văn A"
    }
    create_response = client.post("/api/v1/farms/", json=farm_data)
    farm_id = create_response.json()["id"]
    
    # Get farm
    response = client.get(f"/api/v1/farms/{farm_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == farm_id
    assert data["name"] == "Test Farm"


def test_get_nonexistent_farm(client):
    """Test getting a farm that doesn't exist"""
    response = client.get("/api/v1/farms/999")
    assert response.status_code == 404


def test_update_farm(client):
    """Test updating a farm"""
    # Create farm
    farm_data = {
        "name": "Test Farm",
        "location": "Hà Nội",
        "total_chicken": 1000
    }
    create_response = client.post("/api/v1/farms/", json=farm_data)
    farm_id = create_response.json()["id"]
    
    # Update farm
    update_data = {
        "name": "Updated Farm",
        "total_chicken": 2000
    }
    response = client.put(f"/api/v1/farms/{farm_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Farm"
    assert data["total_chicken"] == 2000


def test_delete_farm(client):
    """Test deleting a farm"""
    # Create farm
    farm_data = {
        "name": "Test Farm",
        "location": "Hà Nội",
        "total_chicken": 1000
    }
    create_response = client.post("/api/v1/farms/", json=farm_data)
    farm_id = create_response.json()["id"]
    
    # Delete farm
    response = client.delete(f"/api/v1/farms/{farm_id}")
    assert response.status_code == 204
    
    # Verify deleted
    response = client.get(f"/api/v1/farms/{farm_id}")
    assert response.status_code == 404

