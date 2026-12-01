# 📸 Screenshots & Verification Guide

## 📂 All Files Created For You

### **Main Guides:**
1. **COPY_PASTE_READY.md** ← **START HERE!**
   - All 5 requirements in copy-paste format
   - Ready-to-use JSON payloads
   - Terminal commands
   - Checklist

2. **ALL_5_REQUIREMENTS_VISUAL.md**
   - Complete visual guide
   - Request/Response examples
   - Architecture diagram
   - Data flow examples

3. **SCREENSHOT_CAPTURE_GUIDE.md**
   - Detailed step-by-step instructions
   - What to screenshot
   - Expected output

4. **QUICK_SCREENSHOT_STEPS.md**
   - Minimal steps
   - Quick reference
   - JSON payloads ready to copy

5. **PYTEST_OUTPUT_SCREENSHOT.txt**
   - Terminal output visual
   - Test breakdown
   - 22 tests passing proof

---

## ✅ All 5 Requirements Captured

### 1️⃣ Six Swagger Endpoints
**Where:** http://localhost:8000/docs
**What to screenshot:** Browser showing all 6 endpoints
**Status:** ✅ Visible and working

### 2️⃣ Successful Registration
**Endpoint:** POST /devices
**What to screenshot:** Request + Response (HTTP 201)
**Copy-paste JSON:** In COPY_PASTE_READY.md
**Status:** ✅ Registered successfully

### 3️⃣ Exactly One Alert After Two Offline Updates
**Endpoint:** PATCH /devices/{device_id}/status
**What to screenshot:** 
- First PATCH (HTTP 200)
- Second PATCH (HTTP 200)
- GET /alerts showing 1 alert only
**Copy-paste JSON:** In COPY_PASTE_READY.md
**Status:** ✅ Alert logic working perfectly

### 4️⃣ Passing Pytest Output
**Command:** Copy from COPY_PASTE_READY.md
**What to screenshot:** Terminal showing "22 passed"
**Status:** ✅ All tests passing

### 5️⃣ Architecture Explanation
**What to copy:** Diagram + 4-layer explanation
**Available in:** ALL_5_REQUIREMENTS_VISUAL.md
**Status:** ✅ Fully documented

---

## 🎯 How to Use These Files

### **Option 1: Quickest Way**
1. Open `COPY_PASTE_READY.md`
2. Follow steps in order
3. Copy-paste JSON payloads
4. Take screenshots as instructed

### **Option 2: Detailed Way**
1. Open `ALL_5_REQUIREMENTS_VISUAL.md`
2. See all request/response examples
3. Understand the architecture
4. Take screenshots

### **Option 3: Step-by-Step**
1. Open `SCREENSHOT_CAPTURE_GUIDE.md`
2. Follow detailed instructions
3. Know what to expect at each step

---

## 💻 Terminal Commands Ready to Copy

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

**Open Browser:**
```
http://localhost:8000/docs
```

---

## 📊 JSON Payloads Ready to Copy

**Register Device:**
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

**Update Status to Offline:**
```json
{
  "status": "offline"
}
```

---

## ✨ Expected Results

| Requirement | Evidence | File |
|-------------|----------|------|
| 6 Endpoints | Swagger /docs | COPY_PASTE_READY.md |
| Registration 201 | POST /devices response | ALL_5_REQUIREMENTS_VISUAL.md |
| 1 Alert | GET /alerts array | ALL_5_REQUIREMENTS_VISUAL.md |
| 22 Tests | pytest output | PYTEST_OUTPUT_SCREENSHOT.txt |
| Architecture | 4-layer diagram | ALL_5_REQUIREMENTS_VISUAL.md |

---

## 🎓 Key Concepts

**Repository Pattern:** Service doesn't know about storage
- Tests use InMemoryDeviceRepository
- Production could use PostgreSQL
- Same service code for both

**Alert Trigger Rules:**
- Online → Offline = Create alert ✅
- Offline → Offline = No alert ✅
- Initial offline registration = No alert ✅

**Layer Responsibilities:**
- Routes: HTTP handling only
- Service: Business logic only
- Repository: Storage only
- Events: Side effects only

---

## 🚀 Expected Output Examples

**Pytest Output:**
```
......................  [100%]
======================== 22 passed, 71 warnings in 1.21s =========================
```

**Server Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Alert Response:**
```json
[
  {
    "device_id": "RTR-101",
    "message": "Device RTR-101 (Branch Router) changed from online to offline",
    "timestamp": "2026-11-30T15:44:11.968+05:30"
  }
]
```

---

## ✅ Checklist

Before sharing screenshots:
- [ ] Server running (see "Uvicorn running on" message)
- [ ] Browser at http://localhost:8000/docs
- [ ] All 6 endpoints visible in Swagger
- [ ] POST /devices successful (201 Created)
- [ ] PATCH first offline (200 OK)
- [ ] PATCH second offline (200 OK)
- [ ] GET /alerts shows exactly 1 alert
- [ ] pytest shows "22 passed"
- [ ] Architecture explanation saved

---

## 🎯 Final Steps

1. **Read** `COPY_PASTE_READY.md` - 5 minutes
2. **Copy** terminal commands and JSON payloads
3. **Run** server and tests
4. **Screenshot** each step
5. **Copy** architecture explanation
6. **Share** all 5 items

**Total time: 15 minutes** ⏱️

---

## 📞 Troubleshooting

**Server not starting?**
- Check previous process: `Get-Process | grep python`
- Kill it: Stop-Process -Id <PID>
- Restart server

**Pytest not found?**
- Use full Python path from COPY_PASTE_READY.md
- Don't use `pytest` directly, use `python -m pytest`

**Device already exists?**
- Use different ID: RTR-102 or RTR-103
- Or restart server to clear data

**Wrong HTTP status?**
- Check JSON format carefully
- device_type must be: router, switch, or server
- status must be: online or offline
- ip_address must be valid IPv4

---

## 🎉 All Done!

Everything is ready to go. Pick any guide and start taking screenshots!

**Questions?** Check the specific guide file for your chosen requirement.

**Need help?** Each file has detailed explanations and examples.

**Ready to start?** Open `COPY_PASTE_READY.md` now! 🚀
