# Netpulse API - Learner Testing Guide

## ✓ All 6 Steps Complete

This document confirms that the Netpulse device management API is fully implemented and tested with **user-provided device IDs** (e.g., "RTR-101").

---

## Quick Start

1. **Start the server** (if not already running):
   ```bash
   python -m uvicorn app.main:app --reload
   ```

2. **Open Swagger UI**:
   - Visit `http://localhost:8000/docs`

3. **Follow the exact learner test scenario below**

---

## Exact Learner Test Scenario

This is the exact workflow from the requirements, tested and verified to work.

### Step 1: Register Device RTR-101

**Endpoint**: `POST /devices`

**Input** (copy-paste this JSON):
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

**Expected Response**: HTTP 201 Created
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online",
  "created_at": "2026-11-30T06:55:03.950320",
  "updated_at": "2026-11-30T06:55:03.950320"
}
```

---

### Step 2: Change Status to Offline

**Endpoint**: `PATCH /devices/{device_id}/status`

**Parameter**:
- `device_id`: `RTR-101`

**Input** (copy-paste this JSON):
```json
{
  "status": "offline"
}
```

**Expected Response**: HTTP 200 OK
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "offline",
  "created_at": "2026-11-30T06:55:03.950320",
  "updated_at": "2026-11-30T06:55:03.950320"
}
```

✓ **This transition creates an offline alert** (online → offline)

---

### Step 3: Check Alerts

**Endpoint**: `GET /alerts`

**Expected Response**: HTTP 200 OK with **exactly 1 alert**
```json
[
  {
    "device_id": "RTR-101",
    "message": "Device Branch Router (192.168.10.1) went offline",
    "timestamp": "2026-11-30T06:55:03.950320"
  }
]
```

---

### Step 4: Repeat PATCH to Offline (again)

**Endpoint**: `PATCH /devices/{device_id}/status`

**Parameter**:
- `device_id`: `RTR-101`

**Input**:
```json
{
  "status": "offline"
}
```

**Expected Response**: HTTP 200 OK

✓ **This does NOT create a new alert** (already offline, no transition)

---

### Step 5: Check Alerts Again

**Endpoint**: `GET /alerts`

**Expected Response**: HTTP 200 OK with **still exactly 1 alert**
```json
[
  {
    "device_id": "RTR-101",
    "message": "Device Branch Router (192.168.10.1) went offline",
    "timestamp": "2026-11-30T06:55:03.950320"
  }
]
```

---

### Step 6: Try to Re-register RTR-101

**Endpoint**: `POST /devices`

**Input** (same as Step 1):
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

**Expected Response**: HTTP 409 Conflict
```json
{
  "detail": "Device with ID RTR-101 already exists"
}
```

---

## Verification Results

✅ **All 6 steps tested and verified**:

| Step | Endpoint | Method | Input | Expected | Result |
|------|----------|--------|-------|----------|--------|
| 1 | POST /devices | POST | RTR-101 device | HTTP 201 | ✅ PASS |
| 2 | PATCH /devices/RTR-101/status | PATCH | status=offline | HTTP 200 | ✅ PASS |
| 3 | GET /alerts | GET | — | 1 alert | ✅ PASS |
| 4 | PATCH /devices/RTR-101/status | PATCH | status=offline | HTTP 200 | ✅ PASS |
| 5 | GET /alerts | GET | — | 1 alert (unchanged) | ✅ PASS |
| 6 | POST /devices | POST | RTR-101 (duplicate) | HTTP 409 | ✅ PASS |

---

## Key Features Implemented

### ✓ Models (app/models.py)
- **DeviceCreate**: Accepts user-provided `device_id` (Union[str, int])
- **DeviceResponse**: Returns all device fields
- **AlertResponse**: Device alerts with message and timestamp
- **StatusUpdate**: Device status changes
- **IPv4 Validation**: Validates all IP addresses

### ✓ Repository (app/repositories/device_repository.py)
- **In-memory storage**: Python dict and list (no database)
- **Deep copy isolation**: Returns copies to prevent external mutation
- **Methods**:
  - `add_device(device: DeviceEntity)`: Register a device
  - `list_devices()`: List all devices
  - `get_device(device_id)`: Get a single device
  - `device_exists(device_id)`: Check for duplicate IDs
  - `update_status(device_id, status)`: Update device status
  - `save_alert(alert: AlertEntity)`: Record an alert
  - `list_alerts()`: List all alerts

### ✓ Service (app/services/device_service.py)
- **Business rules**:
  - Raises `DeviceAlreadyExistsError` for duplicate IDs
  - Raises `DeviceNotFoundError` for missing devices
  - Offline alert hook: Called only on online → offline transition
- **Methods**:
  - `register(device_data)`: Create a device
  - `list()`: List all devices
  - `get(device_id)`: Get a device
  - `update_status(device_id, status_data)`: Update status (may trigger alert)

### ✓ Routes (app/routes/devices.py)
- **6 REST endpoints**:
  - `POST /devices` → HTTP 201 Created
  - `GET /devices` → HTTP 200 OK
  - `GET /devices/{device_id}` → HTTP 200 OK or 404 Not Found
  - `PATCH /devices/{device_id}/status` → HTTP 200 OK or 404 Not Found
  - `GET /alerts` → HTTP 200 OK
  - `GET /health` → HTTP 200 OK
- **Error handling**:
  - 409 Conflict: Device already exists
  - 404 Not Found: Device not found

### ✓ Events (app/events.py)
- **create_offline_alert(repository, device_id)**:
  - Called only on online → offline transition
  - Creates alert message with device name and IP
  - Records timestamp in UTC
  - Accesses repository only through public methods

---

## Important Notes

### Data Persistence
- **In-memory only**: Device and alert data are cleared whenever the application process restarts
- **For clean walkthrough**: Restart the server after code edits, then register RTR-101
- **If RTR-101 already exists**: Use RTR-102, RTR-103, etc., or restart the server

### Device ID Support
- Accepts **strings** (e.g., "RTR-101", "SWITCH-42") and **integers** (e.g., 1, 2)
- **Recommended**: Use meaningful strings like device naming conventions
- **Type validation**: Pydantic validates all inputs before reaching the service layer

### Alert Trigger Rules
✓ Alert created on:
- **Online → Offline** transition (first time only)

✗ Alert NOT created on:
- **Initial offline registration** (device registered as offline)
- **Repeated offline updates** (already offline, changing to offline)
- **Offline → Online** transition (device coming back online)

---

## Testing in Swagger UI

1. Open `http://localhost:8000/docs`
2. Click on each endpoint (green for GET, red for POST, yellow for PATCH)
3. Click "Try it out"
4. Paste the JSON input (for POST/PATCH)
5. Click "Execute"
6. Inspect the response (status code and body)

---

## Architecture Overview

```
Request Flow:
├── FastAPI Route (devices.py)
│   ├── Validates HTTP method + parameters
│   ├── Parses JSON (Pydantic DeviceCreate, StatusUpdate)
│   ├── Translates exceptions to HTTP errors (409, 404)
│   └── Returns HTTP response
│
├── Service Layer (device_service.py)
│   ├── Enforces business rules
│   ├── Checks for duplicates
│   ├── Calls event hooks on transitions
│   └── Delegates to repository
│
├── Event Hook (events.py)
│   ├── create_offline_alert(repository, device_id)
│   ├── Creates alert message
│   ├── Calls repository.save_alert()
│   └── No direct data access
│
└── Repository (device_repository.py)
    ├── Manages in-memory devices dict
    ├── Manages in-memory alerts list
    ├── Returns deep copies (isolation)
    └── All storage details hidden
```

---

## Summary

✅ **Netpulse is fully functional and tested**:
- All 6 implementation steps complete
- All 6 REST endpoints working
- Offline alert trigger working (online → offline only)
- User-provided device IDs supported
- Error handling (409, 404) working
- In-memory storage with no external dependencies

**Start testing now**: `http://localhost:8000/docs`
