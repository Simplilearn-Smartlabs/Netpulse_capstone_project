# Netpulse - Device Management API

A modular FastAPI-based device management system with event-driven architecture.

## Features

- **Device Management**: Create, read, update, and delete devices
- **Status Tracking**: Track device status (online, offline, maintenance)
- **Event System**: Event-driven architecture with event publishing
- **Modular Design**: Clean separation of concerns with routes, services, and repositories

## Project Structure

```
app/
├── main.py                 # FastAPI application entry point
├── models.py              # Pydantic models for validation
├── events.py              # Event system and event bus
├── routes/
│   ├── __init__.py
│   └── devices.py         # Device endpoints
├── services/
│   ├── __init__.py
│   └── device_service.py  # Business logic
└── repositories/
    ├── __init__.py
    └── device_repository.py # Data access layer
```

## Setup

1. Create a virtual environment (optional but recommended):
```bash
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

Start the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

Access the interactive API documentation at `http://localhost:8000/docs`

## API Endpoints

### Health Check
- `GET /health` - Health check endpoint

### Devices
- `POST /devices` - Create a new device
- `GET /devices` - List all devices (with optional status filter)
- `GET /devices/{device_id}` - Get a specific device
- `PUT /devices/{device_id}` - Update a device
- `DELETE /devices/{device_id}` - Delete a device

### Query Parameters
- `status` - Filter devices by status: `online`, `offline`, or `maintenance`

## Example Usage

### Create a Device
```bash
curl -X POST "http://localhost:8000/devices" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Router-001",
    "device_type": "router",
    "status": "online",
    "location": "Data Center 1"
  }'
```

### List All Devices
```bash
curl "http://localhost:8000/devices"
```

### Filter by Status
```bash
curl "http://localhost:8000/devices?status=online"
```

### Get a Specific Device
```bash
curl "http://localhost:8000/devices/1"
```

### Update a Device
```bash
curl -X PUT "http://localhost:8000/devices/1" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "maintenance"
  }'
```

### Delete a Device
```bash
curl -X DELETE "http://localhost:8000/devices/1"
```

## Testing

Run tests with pytest:
```bash
pytest
```

Run tests with verbose output:
```bash
pytest -v
```

## Architecture

### Routes Layer
Handles HTTP requests and responses. Defined in `app/routes/devices.py`.

### Service Layer
Contains business logic and event publishing. Defined in `app/services/device_service.py`.

### Repository Layer
Manages data access and in-memory storage. Defined in `app/repositories/device_repository.py`.

### Event System
Publishes events when device operations occur. Defined in `app/events.py`.

## Notes

- This application uses in-memory storage and does not persist data to a database
- Data will be lost when the application restarts
- For production use, integrate with a database (PostgreSQL, MySQL, etc.) by extending the repository layer
