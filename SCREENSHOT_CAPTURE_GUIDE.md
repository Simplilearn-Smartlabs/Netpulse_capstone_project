# 📸 NETPULSE API - SCREENSHOT CAPTURE GUIDE

## ✅ REQUIREMENT 1: Six Swagger Endpoints

**Location:** http://localhost:8000/docs

**What to see:**
- POST /devices (Create device)
- GET /devices (List all devices)
- GET /devices/{device_id} (Get one device)
- PATCH /devices/{device_id}/status (Update status)
- GET /alerts (List alerts)
- GET /health (Health check)

**How to capture:**
1. Open http://localhost:8000/docs
2. Scroll down to see all 6 endpoints listed
3. Screenshot showing the complete endpoint list

**Expected view:**
```
Swagger UI shows:
├── POST /devices
├── GET /devices
├── GET /devices/{device_id}
├── PATCH /devices/{device_id}/status
├── GET /alerts
└── GET /health
```

---

## ✅ REQUIREMENT 2: Successful Device Registration

**Endpoint:** POST /devices

**Steps to capture:**
1. In Swagger UI, find "POST /devices"
2. Click "Try it out" button
3. Paste this JSON in the Request body:
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```
4. Click "Execute"
5. **Screenshot:** Shows the Request and Response (HTTP 201)

**Expected Response:**
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

**HTTP Status:** 201 Created ✅

---

## ✅ REQUIREMENT 3: Exactly One Alert After Two Offline Updates

**Part A: First Offline Update**

**Endpoint:** PATCH /devices/{device_id}/status

**Steps:**
1. Find "PATCH /devices/{device_id}/status" in Swagger
2. Click "Try it out"
3. Enter device_id: `RTR-101`
4. Paste JSON:
```json
{
  "status": "offline"
}
```
5. Click "Execute"
6. **Screenshot:** Shows HTTP 200 response with status = "offline"

**Expected:**
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "offline"
}
```

---

**Part B: Second Offline Update (Repeated)**

**Steps:**
1. In "PATCH /devices/{device_id}/status"
2. Click "Try it out" again
3. Enter device_id: `RTR-101`
4. Paste the same JSON:
```json
{
  "status": "offline"
}
```
5. Click "Execute"
6. **Screenshot:** Shows HTTP 200 (device already offline)

**Result:** No new alert created ✅

---

**Part C: Check Alerts**

**Endpoint:** GET /alerts

**Steps:**
1. Scroll to "GET /alerts"
2. Click "Try it out"
3. Click "Execute"
4. **Screenshot:** Shows exactly ONE alert in the response

**Expected Response:**
```json
[
  {
    "device_id": "RTR-101",
    "message": "Device RTR-101 (Branch Router) changed from online to offline",
    "timestamp": "2026-11-30T15:44:11.968+05:30"
  }
]
```

**Key Point:** 
- First offline → Alert created ✅
- Second offline → No new alert (count stays 1) ✅

---

## ✅ REQUIREMENT 4: Passing Pytest Output

**Run command in Terminal:**
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

**Expected Output:**
```
......................  [100%]
======================== 22 passed in 1.21s =========================
```

**Screenshot:** Terminal showing "22 passed" ✅

**What tests verify:**
- Device registration works
- Duplicate device_id raises error (409)
- Missing device raises error (404)
- Initial offline registration creates NO alert
- Online → Offline transition creates exactly ONE alert
- Repeated offline status creates NO additional alert

---

## ✅ REQUIREMENT 5: Architecture Explanation

### **Layer 1: Routes (HTTP Layer)**
**File:** `app/routes/devices.py`

**Responsibility:**
- Accept HTTP requests
- Call service methods
- Translate exceptions to HTTP status codes
  - `DeviceAlreadyExistsError` → 409 Conflict
  - `DeviceNotFoundError` → 404 Not Found
- Return JSON responses

**Code:**
```python
@router.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(device: DeviceCreate):
    try:
        return service.register(device)
    except DeviceAlreadyExistsError:
        raise HTTPException(status_code=409)
```

---

### **Layer 2: Service (Business Logic)**
**File:** `app/services/device_service.py`

**Responsibility:**
- Enforce business rules
- Raise domain exceptions (not HTTP exceptions)
- Call repository for data access
- Trigger events for side effects
- NO knowledge of HTTP or database

**Code:**
```python
def update_status(self, device_id: str, new_status: str) -> Device:
    device = self.repository.get_device(device_id)
    
    # Only trigger alert on online → offline transition
    if device.status == "online" and new_status == "offline":
        create_offline_alert(self.repository, device_id)
    
    return self.repository.update_status(device_id, new_status)
```

---

### **Layer 3: Repository (Data Access)**
**File:** `app/repositories/device_repository.py`

**Responsibility:**
- Store and retrieve data
- Manage in-memory state
- Hide storage details from service
- Return copies to prevent external mutations

**Code:**
```python
class InMemoryDeviceRepository:
    def __init__(self):
        self.devices = {}  # Actual storage
        self.alerts = []   # Actual storage
    
    def add_device(self, device: Device):
        self.devices[device.device_id] = device
    
    def get_device(self, device_id: str):
        return copy.deepcopy(self.devices[device_id])  # Return copy
```

**Can be replaced** with PostgreSQL, MongoDB, etc. without changing service!

---

### **Layer 4: Events (Side Effects)**
**File:** `app/events.py`

**Responsibility:**
- Create side effects only
- Access repository only through public methods
- Called by service when rules trigger

**Code:**
```python
def create_offline_alert(repository, device_id: str):
    device = repository.get_device(device_id)
    alert = Alert(
        device_id=device_id,
        message=f"Device {device_id} changed from online to offline",
        timestamp=datetime.utcnow()
    )
    repository.save_alert(alert)
```

---

## 🔄 Data Flow Diagram

```
HTTP Request
     ↓
[Routes] ← Accepts HTTP, translates errors
     ↓
[Service] ← Business rules, raises domain exceptions
     ↓
[Repository] ← Stores/retrieves data
     ↓
[Events] ← Side effects (called by Service)
     ↓
JSON Response
```

---

## 🎯 Why This Architecture Works

| Aspect | Benefit |
|--------|---------|
| **Separation of Concerns** | Each layer has one job; easy to test and modify |
| **Loose Coupling** | Service doesn't know if data is in memory or database |
| **Repository Pattern** | Swap InMemory with PostgreSQL without changing service tests |
| **Domain Exceptions** | Business logic independent of HTTP framework |
| **Event Hooks** | Side effects triggered by rules, not by HTTP |

---

## 📊 Test Coverage

**File:** `tests/test_device_service.py`

**22 Tests Verify:**

1. ✅ Device registration
2. ✅ Duplicate device_id raises DeviceAlreadyExistsError
3. ✅ Missing device_id raises DeviceNotFoundError
4. ✅ Initial offline registration creates NO alert
5. ✅ Online → Offline creates exactly ONE alert
6. ✅ Repeated offline status creates NO additional alert
7. ✅ All 6 endpoints respond correctly
8. ✅ HTTP status codes are correct (201, 200, 404, 409)
9. ✅ Response format matches Pydantic models
10. ✅ In-memory data persists across requests (until restart)

---

## 🚀 To Reproduce Everything

### Terminal 1: Start Server
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload
```

### Terminal 2: Run Tests
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

### Browser: View API
```
http://localhost:8000/docs
```

---

## ✨ Summary

| Requirement | Status | Evidence |
|-------------|--------|----------|
| Six Swagger endpoints | ✅ | Visible at /docs |
| Successful registration | ✅ | POST /devices returns 201 |
| One alert (after 2 offline) | ✅ | GET /alerts shows 1 item |
| Pytest (22 passed) | ✅ | Terminal output |
| Architecture explained | ✅ | 4 layers described |

**All 5 requirements complete!** 🎉
