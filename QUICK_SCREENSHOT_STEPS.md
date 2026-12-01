# 📸 QUICK SCREENSHOT STEPS - Copy & Paste

## 🎯 REQUIREMENT 1: Six Endpoints Screenshot

**URL:** http://localhost:8000/docs

**What to capture:**
- Scroll down Swagger UI
- Show all 6 endpoints:
  - POST /devices
  - GET /devices
  - GET /devices/{device_id}
  - PATCH /devices/{device_id}/status
  - GET /alerts
  - GET /health

---

## 🎯 REQUIREMENT 2: Successful Registration

**In Swagger UI → POST /devices → Try it out**

**Copy-paste this JSON:**
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

**Click Execute**

**Screenshot:** Shows Request + Response (201 Created)

---

## 🎯 REQUIREMENT 3: Exactly One Alert

### Step 1: First PATCH (online → offline)
**In Swagger UI → PATCH /devices/{device_id}/status → Try it out**

- device_id: `RTR-101`
- Request body:
```json
{
  "status": "offline"
}
```
**Click Execute → Screenshot (HTTP 200)**

---

### Step 2: Second PATCH (offline → offline - no alert)
**Same endpoint → Try it out**

- device_id: `RTR-101`
- Request body:
```json
{
  "status": "offline"
}
```
**Click Execute → Screenshot (HTTP 200)**

---

### Step 3: GET /alerts (shows 1 alert)
**In Swagger UI → GET /alerts → Try it out**

**Click Execute → Screenshot**

**Shows exactly 1 alert:**
```json
[
  {
    "device_id": "RTR-101",
    "message": "Device RTR-101 (Branch Router) changed from online to offline",
    "timestamp": "2026-11-30T..."
  }
]
```

---

## 🎯 REQUIREMENT 4: Pytest Passing Output

**In Terminal:**
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

**Wait for output:**
```
......................  [100%]
======================== 22 passed in 1.21s =========================
```

**Screenshot:** Terminal showing "22 passed"

---

## 🎯 REQUIREMENT 5: Architecture Explanation

**Here's the diagram to copy:**

```
┌─────────────────────────────────────────────────┐
│          HTTP REQUEST (Browser/Client)          │
└──────────────────┬──────────────────────────────┘
                   │
         ┌─────────▼──────────┐
         │  ROUTES LAYER      │ app/routes/devices.py
         │  (HTTP handling)   │
         │  - Accept requests │
         │  - Convert errors  │
         │  - Return JSON     │
         └─────────┬──────────┘
                   │
         ┌─────────▼──────────────┐
         │  SERVICE LAYER         │ app/services/device_service.py
         │  (Business logic)      │
         │  - Check duplicates    │
         │  - Enforce rules       │
         │  - Trigger events      │
         └─────────┬──────────────┘
                   │
         ┌─────────▼──────────────┐
         │  REPOSITORY LAYER      │ app/repositories/device_repository.py
         │  (Data access)         │
         │  - Store devices       │
         │  - Store alerts        │
         │  - Return copies       │
         └─────────┬──────────────┘
                   │
         ┌─────────▼──────────────┐
         │  EVENTS LAYER          │ app/events.py
         │  (Side effects)        │
         │  - Create alerts       │
         │  - Only on transitions │
         └─────────┬──────────────┘
                   │
         ┌─────────▼──────────────┐
         │  JSON RESPONSE         │
         │  (Back to browser)     │
         └────────────────────────┘
```

**Key Points:**
1. **Routes** = HTTP layer (accepts requests, returns errors)
2. **Service** = Business logic (checks rules, calls repository)
3. **Repository** = Data access (stores in memory, can swap to DB)
4. **Events** = Side effects (triggered by service)

**Why it matters:**
- Each layer has ONE job
- Service doesn't know about HTTP
- Service doesn't know about database
- Can replace Repository with PostgreSQL without changing Service

---

## 🎁 BONUS: Terminal Commands

**Start Server:**
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m uvicorn app.main:app --reload
```

**Run Tests:**
```powershell
cd C:\Users\bsuraset\"OneDrive - Cisco"\Desktop\Netpulse
C:\Users\bsuraset\AppData\Local\Python\pythoncore-3.14-64\python.exe -m pytest -q tests/test_device_service.py
```

**Open API Docs:**
```
http://localhost:8000/docs
```

---

## ✅ All 5 Requirements Checklist

- [ ] Screenshot 1: Six Swagger endpoints visible
- [ ] Screenshot 2: Successful registration (HTTP 201)
- [ ] Screenshot 3: First offline update (HTTP 200)
- [ ] Screenshot 4: Second offline update (HTTP 200)
- [ ] Screenshot 5: GET /alerts shows exactly 1 alert
- [ ] Screenshot 6: Pytest output "22 passed"
- [ ] Copy: Architecture explanation & diagram
- [ ] Copy: This quick reference guide

**Done!** You now have all 5 requirements documented with copy-paste steps. 🎉
