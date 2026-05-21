# Farm AI Backend - API Reference

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
Currently no authentication. Future versions will implement JWT bearer tokens.

---

## Farms API

### Get All Farms
Retrieve a paginated list of all farms.

**Request:**
```http
GET /farms?skip=0&limit=100
```

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| skip | integer | No | 0 | Number to skip (pagination) |
| limit | integer | No | 100 | Max results (max 100) |

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Farm A",
    "location": "Hà Nội",
    "total_chicken": 1000,
    "manager_name": "Nguyễn Văn A",
    "description": "Description",
    "created_at": "2026-05-18T10:20:30.123456",
    "updated_at": "2026-05-18T10:20:30.123456"
  }
]
```

---

### Get Farm by ID
Retrieve details for a specific farm.

**Request:**
```http
GET /farms/{farm_id}
```

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| farm_id | integer | Yes | The farm ID |

**Response (200 OK):**
```json
{
  "id": 1,
  "name": "Farm A",
  "location": "Hà Nội",
  "total_chicken": 1000,
  "manager_name": "Nguyễn Văn A",
  "description": "Description",
  "created_at": "2026-05-18T10:20:30.123456",
  "updated_at": "2026-05-18T10:20:30.123456"
}
```

**Errors:**
- `404 Not Found`: Farm doesn't exist
- `500 Internal Server Error`: Server error

---

### Create Farm
Create a new farm.

**Request:**
```http
POST /farms/

Content-Type: application/json

{
  "name": "New Farm",
  "location": "TP Hồ Chí Minh",
  "total_chicken": 500,
  "manager_name": "Trần Văn B",
  "description": "Optional description"
}
```

**Request Body:**
| Field | Type | Required | Validation |
|-------|------|----------|-----------|
| name | string | Yes | 1-255 characters |
| location | string | Yes | 1-255 characters |
| total_chicken | integer | No | >= 0 |
| manager_name | string | No | 1-255 characters |
| description | string | No | Text |

**Response (201 Created):**
```json
{
  "id": 2,
  "name": "New Farm",
  "location": "TP Hồ Chí Minh",
  "total_chicken": 500,
  "manager_name": "Trần Văn B",
  "description": "Optional description",
  "created_at": "2026-05-18T10:25:00.123456",
  "updated_at": "2026-05-18T10:25:00.123456"
}
```

**Errors:**
- `400 Bad Request`: Farm name already exists
- `422 Unprocessable Entity`: Invalid input data
- `500 Internal Server Error`: Server error

---

### Update Farm
Update an existing farm.

**Request:**
```http
PUT /farms/{farm_id}

Content-Type: application/json

{
  "name": "Updated Farm Name",
  "total_chicken": 1500
}
```

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| farm_id | integer | Yes | The farm ID |

**Request Body:**
All fields are optional. Only provided fields will be updated.

| Field | Type | Validation |
|-------|------|-----------|
| name | string | 1-255 characters |
| location | string | 1-255 characters |
| total_chicken | integer | >= 0 |
| manager_name | string | 1-255 characters |
| description | string | Text |

**Response (200 OK):**
Updated farm object (same structure as Get Farm)

**Errors:**
- `404 Not Found`: Farm doesn't exist
- `422 Unprocessable Entity`: Invalid input data  
- `500 Internal Server Error`: Server error

---

### Delete Farm
Delete a farm.

**Request:**
```http
DELETE /farms/{farm_id}
```

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| farm_id | integer | Yes | The farm ID |

**Response (204 No Content)**

**Errors:**
- `404 Not Found`: Farm doesn't exist
- `500 Internal Server Error`: Server error

---

## Sensors API

### Get Farm Sensors
Retrieve sensor logs for a specific farm.

**Request:**
```http
GET /sensors/{farm_id}?hours=24&skip=0&limit=100
```

**Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| farm_id | integer | Yes | - | The farm ID |
| hours | integer | No | 24 | Lookback period (hours) |
| skip | integer | No | 0 | Pagination offset |
| limit | integer | No | 100 | Max results |

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "farm_id": 1,
    "temperature": 25.5,
    "humidity": 60.0,
    "water_level": 80.0,
    "feed_level": 70.0,
    "created_at": "2026-05-18T10:30:00.123456"
  }
]
```

**Errors:**
- `404 Not Found`: Farm doesn't exist
- `500 Internal Server Error`: Server error

---

### Create Sensor Log
Create a new sensor reading.

**Request:**
```http
POST /sensors/

Content-Type: application/json

{
  "farm_id": 1,
  "temperature": 28.5,
  "humidity": 65.0,
  "water_level": 75.0,
  "feed_level": 80.0
}
```

**Request Body:**
| Field | Type | Required | Validation |
|-------|------|----------|-----------|
| farm_id | integer | Yes | > 0, farm must exist |
| temperature | float | Yes | -50 to 50 °C |
| humidity | float | Yes | 0 to 100 % |
| water_level | float | Yes | 0 to 100 % |
| feed_level | float | Yes | 0 to 100 % |

**Response (201 Created):**
```json
{
  "id": 2,
  "farm_id": 1,
  "temperature": 28.5,
  "humidity": 65.0,
  "water_level": 75.0,
  "feed_level": 80.0,
  "created_at": "2026-05-18T10:35:00.123456"
}
```

**Errors:**
- `404 Not Found`: Farm doesn't exist
- `422 Unprocessable Entity`: Invalid sensor data
- `500 Internal Server Error`: Server error

---

### Get Specific Sensor
Retrieve a specific sensor log entry.

**Request:**
```http
GET /sensors/{farm_id}/{sensor_id}
```

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| farm_id | integer | Yes | The farm ID |
| sensor_id | integer | Yes | The sensor log ID |

**Response (200 OK):**
```json
{
  "id": 1,
  "farm_id": 1,
  "temperature": 25.5,
  "humidity": 60.0,
  "water_level": 80.0,
  "feed_level": 70.0,
  "created_at": "2026-05-18T10:30:00.123456"
}
```

**Errors:**
- `404 Not Found`: Sensor log doesn't exist
- `500 Internal Server Error`: Server error

---

## Health & Status

### Root Endpoint
Health check endpoint.

**Request:**
```http
GET /
```

**Response (200 OK):**
```json
{
  "message": "Farm AI Agent Running",
  "version": "1.0.0",
  "status": "healthy"
}
```

---

### Health Check
Detailed health check.

**Request:**
```http
GET /health
```

**Response (200 OK):**
```json
{
  "status": "healthy",
  "environment": "production",
  "debug": false
}
```

---

## Error Responses

All error responses follow this format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes
| Code | Meaning |
|------|---------|
| 200 | OK - Request successful |
| 201 | Created - Resource created |
| 204 | No Content - Success (delete) |
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Resource doesn't exist |
| 422 | Unprocessable Entity - Validation error |
| 500 | Internal Server Error - Server error |

---

## Examples

### Python with Requests
```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Get all farms
response = requests.get(f"{BASE_URL}/farms/")
farms = response.json()

# Create a farm
farm_data = {
    "name": "My Farm",
    "location": "Hà Nội",
    "total_chicken": 1000,
    "manager_name": "John Doe"
}
response = requests.post(f"{BASE_URL}/farms/", json=farm_data)
farm = response.json()

#Create sensor log
sensor_data = {
    "farm_id": farm["id"],
    "temperature": 25.5,
    "humidity": 60.0,
    "water_level": 80.0,
    "feed_level": 70.0
}
response = requests.post(f"{BASE_URL}/sensors/", json=sensor_data)
sensor = response.json()
```

### cURL
```bash
# Get farms
curl -X GET http://localhost:8000/api/v1/farms/

# Create farm
curl -X POST http://localhost:8000/api/v1/farms/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Farm",
    "location": "Hà Nội",
    "total_chicken": 1000,
    "manager_name": "John Doe"
  }'

# Create sensor log
curl -X POST http://localhost:8000/api/v1/sensors/ \
  -H "Content-Type: application/json" \
  -d '{
    "farm_id": 1,
    "temperature": 25.5,
    "humidity": 60.0,
    "water_level": 80.0,
    "feed_level": 70.0
  }'
```

---

## Rate Limiting
Currently not implemented. Will be added in future versions.

## Versioning
API versioning is done via URLs: `/api/v1/`, `/api/v2/`, etc.

## Changelog
See [CHANGELOG.md](./CHANGELOG.md) for version history and changes.
