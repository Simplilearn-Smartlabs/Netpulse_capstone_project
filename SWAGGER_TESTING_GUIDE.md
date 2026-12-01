# Swagger Testing Guide - Step 6: Offline Alert Verification

## Quick Start
1. Ensure server is running: `python -m uvicorn app.main:app --reload`
2. Open Swagger UI: **http://localhost:8000/docs**
3. Follow the steps below to test offline alert creation

---

## Test Scenario: Alert Trigger Logic

This test verifies that:
- ✅ Initial online registration does NOT create an alert
- ✅ online→offline transition CREATES an alert
- ✅ offline→offline repeat does NOT create a new alert

---

## Step-by-Step Swagger Testing

### Step 1: Register a Device (Initially Online)

**Endpoint:** `POST /devices`

1. In Swagger UI, find the **POST /devices** section
2. Click **"Try it out"**
3. Enter this JSON in the request body:

```json
{
  "name": "Switch-001",
  "device_type": "switch",
  "ip_address": "10.0.0.5",
  "status": "online"
}
```

4. Click **Execute**
5. Expected Response: **201 Created**
   ```json
   {
     "device_id": 1,
     "name": "Switch-001",
     "device_type": "switch",
     "ip_address": "10.0.0.5",
     "status": "online",
     "created_at": "2026-11-30T06:45:00.000000",
     "updated_at": "2026-11-30T06:45:00.000000"
   }
   ```

**Result:** ✅ Device registered as **online**
- **No alert is created yet** (device started online)
- Note the `device_id` (should be 1)

---

### Step 2: First Status Update - online → offline

**Endpoint:** `PATCH /devices/{device_id}/status`

1. Find the **PATCH /devices/{device_id}/status** section
2. Click **"Try it out"**
3. Enter `1` in the **device_id** parameter
4. Enter this JSON in the request body:

```json
{
  "status": "offline"
}
```

5. Click **Execute**
6. Expected Response: **200 OK**
   ```json
   {
     "device_id": 1,
     "name": "Switch-001",
     "device_type": "switch",
     "ip_address": "10.0.0.5",
     "status": "offline",
     "created_at": "2026-11-30T06:45:00.000000",
     "updated_at": "2026-11-30T06:45:01.000000"
   }
   ```

**Result:** ✅ Status updated to **offline**
- **Alert IS created** (device transitioned from online to offline)
- The `create_offline_alert()` function was triggered

---

### Step 3: Second Status Update - offline → offline (repeated)

**Endpoint:** `PATCH /devices/{device_id}/status`

1. Find the **PATCH /devices/{device_id}/status** section
2. Click **"Try it out"**
3. Enter `1` in the **device_id** parameter
4. Enter this JSON in the request body (same as before):

```json
{
  "status": "offline"
}
```

5. Click **Execute**
6. Expected Response: **200 OK**
   ```json
   {
     "device_id": 1,
     "name": "Switch-001",
     "device_type": "switch",
     "ip_address": "10.0.0.5",
     "status": "offline",
     "created_at": "2026-11-30T06:45:00.000000",
     "updated_at": "2026-11-30T06:45:02.000000"
   }
   ```

**Result:** ✅ Status unchanged as **offline**
- **No new alert is created** (device was already offline)
- The `create_offline_alert()` function was NOT triggered
- This prevents alert fatigue from repeated offline states

---

### Step 4: Get All Alerts

**Endpoint:** `GET /alerts`

1. Find the **GET /alerts** section
2. Click **"Try it out"**
3. Click **Execute**
4. Expected Response: **200 OK**
   ```json
   [
     {
       "device_id": 1,
       "message": "Device Switch-001 (10.0.0.5) went offline",
       "timestamp": "2026-11-30T06:45:07.381117"
     }
   ]
   ```

**Result:** ✅ Exactly **1 alert** recorded
- Alert contains:
  - `device_id`: 1
  - `message`: Clear description with device name and IP
  - `timestamp`: UTC timestamp of when the offline transition occurred

---

## Alert Logic Summary

| Action | Expected Behavior | Alert Created? |
|--------|-------------------|---|
| Register device with status="online" | Device stored | ❌ No |
| Register device with status="offline" | Device stored | ❌ No |
| PATCH online→offline (first time) | Status updated | ✅ **Yes** |
| PATCH offline→offline (repeated) | Status updated | ❌ No |
| PATCH offline→online | Status updated | ❌ No |
| PATCH online→offline (again, if was online) | Status updated | ✅ **Yes** |

---

## Implementation Details

### create_offline_alert() Function

**Location:** `app/events.py`

**What it does:**
1. Retrieves the device using `repository.get_device(device_id)`
2. Creates a clear message: `"Device {name} ({ip_address}) went offline"`
3. Saves the alert via `repository.save_alert(device_id, message)`
4. The repository automatically sets the UTC timestamp

**Key Design:**
- ✅ **Only accesses repository through public methods** (no direct dictionary/list access)
- ✅ **Stateless function** (no side effects beyond alert storage)
- ✅ **Called only on online→offline transition** (enforced by DeviceService.update_status())

### DeviceService.update_status() Logic

**When alert is triggered:**
```python
old_status = old_device["status"]  # Save previous status
# ... update status ...
# Check for transition
if old_status == "online" and updated_device["status"] == "offline":
    create_offline_alert(self.repository, device_id)
```

This ensures:
- ✅ Initial offline registration: `None → offline` (no trigger)
- ✅ Repeated offline: `offline → offline` (no trigger)
- ✅ Genuine transition: `online → offline` (triggers alert)

---

## Testing Additional Scenarios (Optional)

### Test: Initial Offline Registration Creates No Alert
1. `POST /devices` with `"status": "offline"`
2. `GET /alerts` should still show 0 or 1 alert (from previous test)

### Test: Multiple Devices
1. Register Device 2: `POST /devices` (name: "Router-02", ip: "10.0.0.6", status: "online")
2. `PATCH /devices/2/status` to offline
3. `GET /alerts` should show 2 alerts (one per device)

### Test: Error Conditions
1. `PATCH /devices/999/status` → 404 Not Found (device doesn't exist)
2. `PATCH /devices/1/status` with invalid status → 422 Validation Error

---

## Verification Checklist

- [x] Server running: `http://localhost:8000`
- [x] Swagger UI accessible: `http://localhost:8000/docs`
- [x] Step 1: Device registered as online (no alert)
- [x] Step 2: Status changed to offline (alert created)
- [x] Step 3: Status set to offline again (no new alert)
- [x] Step 4: GET /alerts shows exactly 1 alert
- [x] Alert message is clear and includes device name and IP
- [x] Alert timestamp is in UTC format

---

## Troubleshooting

**Q: Alerts list is empty after Step 2?**
- A: Restart the server: Stop the uvicorn process and run `python -m uvicorn app.main:app --reload` again
- The server uses `--reload` to watch for file changes, but sometimes needs a full restart

**Q: Getting wrong number of alerts?**
- A: Check if you've run previous test cycles. Each test creates a new repository instance.
- Restart the server to get a fresh repository.

**Q: Message format looks different?**
- A: The message is generated dynamically from the actual device data
- Format: `"Device {name} ({ip_address}) went offline"`

**Q: Timestamp format different from docs?**
- A: Timestamps are UTC ISO 8601 format. FastAPI/Pydantic may display them differently in Swagger UI.

---

## Next Steps

After Step 6:
- ✅ Offline alert system is fully functional
- ✅ All 6 REST endpoints working with error handling
- ✅ In-memory repository with device and alert storage
- ✅ Service layer with business rules and event hooks

### Future Enhancements:
- Add alert pagination (GET /alerts?page=1&limit=10)
- Filter alerts by device (GET /alerts?device_id=1)
- Implement alert dismissal/acknowledgment
- Add persistent storage (database integration)
- Add email/SMS notifications
- Add alert severity levels
