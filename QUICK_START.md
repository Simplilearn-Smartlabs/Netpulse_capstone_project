# Netpulse - Quick Start

## 🚀 Start Server
```bash
python -m uvicorn app.main:app --reload
```

## 📖 Open Swagger UI
Visit: **http://localhost:8000/docs**

---

## 🧪 Quick Test (Copy-Paste in Swagger)

### 1️⃣ Register Device
**POST** `/devices`
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```
✅ Expect: HTTP 201

### 2️⃣ Change to Offline
**PATCH** `/devices/RTR-101/status`
```json
{ "status": "offline" }
```
✅ Expect: HTTP 200 (creates alert)

### 3️⃣ View Alerts
**GET** `/alerts`
✅ Expect: HTTP 200 with 1 alert

### 4️⃣ Repeat Offline
**PATCH** `/devices/RTR-101/status`
```json
{ "status": "offline" }
```
✅ Expect: HTTP 200 (NO new alert)

### 5️⃣ Check Alerts
**GET** `/alerts`
✅ Expect: HTTP 200 with 1 alert (unchanged)

### 6️⃣ Try Duplicate
**POST** `/devices` (same as step 1)
✅ Expect: HTTP 409 Conflict

---

## 📡 All Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| POST | `/devices` | Register device |
| GET | `/devices` | List devices |
| GET | `/devices/{device_id}` | Get device |
| PATCH | `/devices/{device_id}/status` | Update status |
| GET | `/alerts` | List alerts |

---

## ⚙️ Project Structure
```
app/
├── main.py                 # FastAPI app
├── models.py               # Pydantic models
├── events.py               # Offline alert hook
├── routes/
│   └── devices.py          # 6 REST endpoints
├── services/
│   └── device_service.py   # Business logic
├── repositories/
│   └── device_repository.py # In-memory storage
└── __init__.py
```

---

## 🔑 Key Features

✅ User-provided device IDs ("RTR-101", "TEST-001", etc.)  
✅ IPv4 validation  
✅ Offline alert on online→offline transition  
✅ No database (in-memory only)  
✅ Deep copy data isolation  
✅ Error handling (409, 404)  
✅ Fully typed with Pydantic  

---

## 📝 Notes

- **Data persists** while server runs
- **Data clears** on server restart
- **Multiple tests**: Use different IDs (RTR-102, RTR-103, etc.)
- **Clean slate**: Restart server for fresh data

---

## 📚 More Info

- **Full guide**: `LEARNER_TESTING_GUIDE.md`
- **Verification**: `FINAL_VERIFICATION.md`
- **Implementation**: `STEP_6_IMPLEMENTATION.md`

**Happy testing! 🎉**
