# 📋 COPY & PASTE READY - All 5 Requirements

---

## 🎯 REQUIREMENT 1: Six Swagger Endpoints

**Where to see:** http://localhost:8000/docs

**Visible endpoints:**
1. 🟢 POST /devices
2. 🔵 GET /devices
3. 🔵 GET /devices/{device_id}
4. 🟡 PATCH /devices/{device_id}/status
5. 🔵 GET /alerts
6. 🔵 GET /health

✅ **Status:** Scroll down Swagger UI and screenshot showing all 6

---

## 🎯 REQUIREMENT 2: Successful Registration

**Step 1:** Open http://localhost:8000/docs

**Step 2:** Find "POST /devices" → Click "Try it out"

**Step 3:** Paste this in Request body:

```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

**Step 4:** Click "Execute"

**Step 5:** Screenshot showing:
- Request JSON
- HTTP 201 Created
- Response JSON with all fields

✅ **Status:** Device registered successfully

---

## 🎯 REQUIREMENT 3: Exactly One Alert After Two Offline Updates

### Part A: First Offline Update

**Endpoint:** PATCH /devices/{device_id}/status

**Step 1:** Find "PATCH /devices/{device_id}/status" → Click "Try it out"

**Step 2:** Enter: `RTR-101` in device_id field

**Step 3:** Paste in Request body:

```json
{
  "status": "offline"
}
```

**Step 4:** Click "Execute"

**Step 5:** Screenshot showing HTTP 200 response

✅ **Alert Created:** First offline transition triggers alert

---

### Part B: Second Offline Update (No Alert)

**Step 1:** Same endpoint → Click "Try it out" again

**Step 2:** Enter: `RTR-101` in device_id field

**Step 3:** Paste same JSON:

```json
{
  "status": "offline"
}
```

**Step 4:** Click "Execute"

**Step 5:** Screenshot showing HTTP 200 response

✅ **No New Alert:** Already offline, so no alert created

---

### Part C: Check Alert Count

**Endpoint:** GET /alerts

**Step 1:** Find "GET /alerts" → Click "Try it out"

**Step 2:** Click "Execute"

**Step 3:** Screenshot showing:

```json
[
  {
    "device_id": "RTR-101",
    "message": "Device RTR-101 (Branch Router) changed from online to offline",
    "timestamp": "2026-11-30T15:44:11.968+05:30"
  }
]
```

**Key Point:** Array has exactly 1 item ✅

---

## 🎯 REQUIREMENT 4: Passing Pytest Output

**Step 1:** Open Terminal

**Step 2:** Copy-paste this command:

```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

**Step 3:** Wait for output:

```
......................  [100%]
======================== 22 passed, 71 warnings in 1.21s =========================
```

**Step 4:** Screenshot showing terminal with output

✅ **Status:** All 22 tests passing (100%)

---

## 🎯 REQUIREMENT 5: Architecture Explanation

### Copy This Diagram:

```
HTTP Request (Browser)
         ↓
    ┌────────────────┐
    │  ROUTES LAYER  │ ← Routes/devices.py
    │  (HTTP)        │   - Accept requests
    │                │   - Return JSON
    │                │   - Convert errors
    └────────┬───────┘
             ↓
    ┌────────────────┐
    │ SERVICE LAYER  │ ← Services/device_service.py
    │ (Business)     │   - Check rules
    │                │   - Validate data
    │                │   - Call repository
    │                │   - Trigger events
    └────────┬───────┘
             ↓
    ┌────────────────┐
    │REPOSITORY LAYER│ ← Repositories/device_repository.py
    │ (Storage)      │   - Store devices
    │                │   - Store alerts
    │                │   - Return copies
    └────────┬───────┘
             ↓
    ┌────────────────┐
    │ EVENTS LAYER   │ ← Events/events.py
    │ (Side Effects) │   - Create alerts
    │                │   - Only when rules met
    └────────┬───────┘
             ↓
    JSON Response
```

### Copy This Explanation:

**Layer 1: Routes (HTTP Layer)**
- Accepts HTTP requests (POST, GET, PATCH)
- Calls service methods
- Translates errors to HTTP codes
  - DeviceAlreadyExistsError → 409
  - DeviceNotFoundError → 404
- Returns JSON responses

**Layer 2: Service (Business Logic)**
- Enforces business rules
- Checks for duplicates
- Validates data
- Calls repository methods
- Triggers events when needed
- **NO knowledge of HTTP or database**

**Layer 3: Repository (Data Access)**
- Stores devices in dictionary
- Stores alerts in list
- Returns deep copies (prevents mutation)
- Hides storage details
- **Can be replaced with PostgreSQL later**

**Layer 4: Events (Side Effects)**
- Called by service when rules are met
- Creates offline alerts
- Only on online→offline transition
- NOT on initial offline
- NOT on repeated offline

**Why This Architecture?**
- Each layer has ONE job
- Easy to test (service tests need no database)
- Easy to replace (swap repository without changing service)
- Clear separation of concerns
- 22 tests prove it works

---

## ✅ Complete Checklist

**Screenshots to capture:**
- [ ] All 6 Swagger endpoints visible
- [ ] POST /devices successful registration (201)
- [ ] PATCH first offline update (200)
- [ ] PATCH second offline update (200)
- [ ] GET /alerts showing exactly 1 alert
- [ ] Terminal output "22 passed"

**Explanations to copy:**
- [ ] Architecture 4-layer diagram
- [ ] Layer responsibilities explanation
- [ ] Why this architecture matters

**All files in this folder:**
```
C:\Users\bsuraset\OneDrive - Cisco\Desktop\Netpulse\
├── ALL_5_REQUIREMENTS_VISUAL.md ← Complete guide
├── SCREENSHOT_CAPTURE_GUIDE.md ← Detailed steps
├── QUICK_SCREENSHOT_STEPS.md ← Copy-paste payloads
├── PYTEST_OUTPUT_SCREENSHOT.txt ← Test results
├── COPY_PASTE_READY.md ← This file
└── (Other project files)
```

---

## 🚀 Quick Start

**Terminal 1 - Start Server:**
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload
```

**Terminal 2 - Run Tests:**
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

**Browser - Open Docs:**
```
http://localhost:8000/docs
```

---

## 🎁 All Payloads Ready to Copy

### Payload 1: Register Device
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

### Payload 2: First Offline
```json
{
  "status": "offline"
}
```

### Payload 3: Second Offline (Same as above)
```json
{
  "status": "offline"
}
```

---

## ✨ Summary

| # | What | How | Evidence |
|---|------|-----|----------|
| 1 | 6 Endpoints | Browse /docs | Screenshot |
| 2 | Register Device | POST with JSON | 201 Created |
| 3 | Alert Logic | PATCH twice + GET | Exactly 1 alert |
| 4 | Tests Pass | Run pytest | 22 passed |
| 5 | Architecture | 4 layers | Diagram + explanation |

**🎉 ALL READY TO COPY! 🎉**
