"""
Tests for sensor data management routes.
"""
import pytest
from models.farm import Farm
from conftest import TestingSessionLocal


@pytest.fixture
def sample_farm(client):
    """Create a sample farm for testing"""
    farm_data = {
        "name": "Test Farm",
        "location": "Hà Nội",
        "total_chicken": 100,
        "manager_name": "Test Manager"
    }
    response = client.post("/api/v1/farms/", json=farm_data)
    return response.json()


def test_get_farm_sensors_empty(client, sample_farm):
    """Test getting sensors for a farm when none exist"""
    response = client.get(f"/api/v1/sensors/{sample_farm['id']}")
    assert response.status_code == 200
    assert response.json() == []


def test_get_farm_sensors_returns_list(client, sample_farm):
    """Test that get_farm_sensors endpoint returns a list"""
    response = client.get(f"/api/v1/sensors/{sample_farm['id']}")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_sensor_log(client, sample_farm):
    """Test creating a sensor log"""
    sensor_data = {
        "farm_id": sample_farm["id"],
        "temperature": 25.5,
        "humidity": 60.0,
        "water_level": 80.0,
        "feed_level": 70.0
    }
    response = client.post("/api/v1/sensors/", json=sensor_data)
    assert response.status_code == 201
    data = response.json()
    assert data["farm_id"] == sample_farm["id"]
    assert data["temperature"] == 25.5
    assert data["humidity"] == 60.0
    assert "id" in data
    assert "created_at" in data


def test_get_farm_sensors_after_create(client, sample_farm):
    """Test retrieving sensor logs after creation"""
    # Create a sensor log
    sensor_data = {
        "farm_id": sample_farm["id"],
        "temperature": 25.5,
        "humidity": 60.0,
        "water_level": 80.0,
        "feed_level": 70.0
    }
    create_response = client.post("/api/v1/sensors/", json=sensor_data)
    sensor_id = create_response.json()["id"]
    
    # Retrieve sensors for the farm
    response = client.get(f"/api/v1/sensors/{sample_farm['id']}")
    assert response.status_code == 200
    sensors = response.json()
    assert len(sensors) == 1
    assert sensors[0]["temperature"] == 25.5


def test_get_specific_sensor(client, sample_farm):
    """Test getting a specific sensor log"""
    # Create sensor
    sensor_data = {
        "farm_id": sample_farm["id"],
        "temperature": 26.0,
        "humidity": 65.0,
        "water_level": 85.0,
        "feed_level": 75.0
    }
    create_response = client.post("/api/v1/sensors/", json=sensor_data)
    sensor_id = create_response.json()["id"]
    
    # Get specific sensor
    response = client.get(f"/api/v1/sensors/{sample_farm['id']}/{sensor_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sensor_id
    assert data["temperature"] == 26.0


def test_create_sensor_for_nonexistent_farm(client):
    """Test creating sensor for non-existent farm"""
    sensor_data = {
        "farm_id": 999,
        "temperature": 25.5,
        "humidity": 60.0,
        "water_level": 80.0,
        "feed_level": 70.0
    }
    response = client.post("/api/v1/sensors/", json=sensor_data)
    assert response.status_code == 404


def test_invalid_sensor_data(client, sample_farm):
    """Test creating sensor with invalid data"""
    # Temperature out of range
    sensor_data = {
        "farm_id": sample_farm["id"],
        "temperature": 100.0,  # Out of range
        "humidity": 60.0,
        "water_level": 80.0,
        "feed_level": 70.0
    }
    response = client.post("/api/v1/sensors/", json=sensor_data)
    assert response.status_code == 422

