# Quick Reference - Netpulse API

## Running the Application

```bash
# Start development server
python -m uvicorn app.main:app --reload

# Server will be available at:
http://localhost:8000

# API Documentation (Swagger UI):
http://localhost:8000/docs

# Health check:
http://localhost:8000/health → {"status":"ok"}
```

## API Endpoints Reference

### Register Device
```
POST /devices
Content-Type: application/json

Request:
{
  "name": "Router-01",
  "device_type": "router",        # "router" | "switch" | "server"
  "ip_address": "192.168.1.1",    # Must be valid IPv4
  "status": "online"              # "online" | "offline" (default: "online")
}

Response: 201 Created
{
  "device_id": 1,
  "name": "Router-01",
  "device_type": "router",
  "ip_address": "192.168.1.1",
  "status": "online",
  "created_at": "2026-11-30T06:45:00.000000",
  "updated_at": "2026-11-30T06:45:00.000000"
}

Errors:
  409 Conflict: IP address already in use
  422 Unprocessable Entity: Invalid IPv4 address
```

### List Devices
```
GET /devices

Response: 200 OK
[
  {
    "device_id": 1,
    "name": "Router-01",
    ...
  }
]
```

### Get Specific Device
```
GET /devices/1

Response: 200 OK
{
  "device_id": 1,
  "name": "Router-01",
  ...
}

Errors:
  404 Not Found: Device doesn't exist
```

### Update Device Status
```
PATCH /devices/1/status
Content-Type: application/json

Request:
{
  "status": "offline"             # "online" | "offline"
}

Response: 200 OK
{
  "device_id": 1,
  "status": "offline",
  "updated_at": "2026-11-30T06:45:30.000000",
  ...
}

Alert Trigger:
  ✓ If old status was "online" and new status is "offline" → Alert created!
  ✗ Otherwise → No alert

Errors:
  404 Not Found: Device doesn't exist
```

### List Alerts
```
GET /alerts

Response: 200 OK
[
  {
    "device_id": 1,
    "message": "Device Router-01 (192.168.1.1) went offline",
    "timestamp": "2026-11-30T06:45:30.381117"
  }
]
```

### Health Check
```
GET /health

Response: 200 OK
{
  "status": "ok"
}
```

## Testing in Swagger UI

### Quick Test (5 steps)

1. **Register Device**
   - Endpoint: POST /devices
   - Input: `{"name":"Device-01","device_type":"router","ip_address":"10.0.0.1","status":"online"}`
   - Expected: 201 Created, device_id: 1

2. **Change Status to Offline**
   - Endpoint: PATCH /devices/1/status
   - Input: `{"status":"offline"}`
   - Expected: 200 OK, Alert created! ✓

3. **Change Status Again (Repeated)**
   - Endpoint: PATCH /devices/1/status
   - Input: `{"status":"offline"}`
   - Expected: 200 OK, No new alert ✓

4. **Get Alerts**
   - Endpoint: GET /alerts
   - Expected: 200 OK, 1 alert in list ✓

5. **Verify Message**
   - Alert should contain: "Device Device-01 (10.0.0.1) went offline"
   - Timestamp should be in UTC ISO 8601 format

## Alert Trigger Rules

| Scenario | Alert Created |
|----------|---|
| Initial registration with status="offline" | ❌ No |
| Initial registration with status="online" | ❌ No |
| online → offline | ✅ **YES** |
| offline → offline (repeated) | ❌ No |
| offline → online | ❌ No |

## HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | GET /devices, PATCH status |
| 201 | Created | POST /devices |
| 404 | Not Found | Device doesn't exist |
| 409 | Conflict | Duplicate IP address |
| 422 | Validation Error | Invalid IPv4 address |

## Common Errors

### 409 Conflict: Duplicate IP
```json
{
  "detail": "Device with IP address 10.0.0.1 already exists"
}
```
**Solution:** Use a different IP address

### 404 Not Found: Device Missing
```json
{
  "detail": "Device with ID 999 not found"
}
```
**Solution:** Use correct device ID from POST response

### 422 Unprocessable Entity: Invalid IPv4
```json
{
  "detail": "Invalid IPv4 address"
}
```
**Solution:** Use valid IPv4 format (e.g., 192.168.1.1)

## Example Curl Commands

### Create Device
```bash
curl -X POST http://localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Switch-001",
    "device_type": "switch",
    "ip_address": "10.0.0.5",
    "status": "online"
  }'
```

### List Devices
```bash
curl http://localhost:8000/devices
```

### Update Status to Offline
```bash
curl -X PATCH http://localhost:8000/devices/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "offline"}'
```

### Get Alerts
```bash
curl http://localhost:8000/alerts
```

### Health Check
```bash
curl http://localhost:8000/health
```

## Project Files

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI app entry point |
| `app/models.py` | Pydantic request/response models |
| `app/events.py` | Alert system and hooks |
| `app/routes/devices.py` | REST endpoint definitions |
| `app/services/device_service.py` | Business logic |
| `app/repositories/device_repository.py` | Data storage |
| `README.md` | Setup and reference |
| `SWAGGER_TESTING_GUIDE.md` | Detailed testing instructions |
| `STEP_6_IMPLEMENTATION.md` | Implementation documentation |

## Key Features

✓ Device registration with IPv4 validation
✓ Device status tracking (online/offline)
✓ Automatic offline alerts on status transition
✓ Duplicate IP prevention
✓ Full error handling (409, 404, 422)
✓ In-memory data storage
✓ Swagger/OpenAPI documentation
✓ Modular architecture

## Architecture

```
Route Layer
  ↓ Catches exceptions
Service Layer
  ↓ Business logic, detects transitions
Events Layer
  ↓ Calls alert hooks
Repository Layer
  ↓ Stores data
```

## Support

- **API Docs:** http://localhost:8000/docs
- **Testing Guide:** See SWAGGER_TESTING_GUIDE.md
- **Implementation Details:** See STEP_6_IMPLEMENTATION.md
- **Full Reference:** See README.md
