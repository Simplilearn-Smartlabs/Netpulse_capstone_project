# Step 6: Offline Alerts - Implementation & Testing Complete

## Implementation Summary

### File: `app/events.py`
#### Function: `create_offline_alert(repository, device_id: int) -> None`

**Implementation:**
```python
def create_offline_alert(repository, device_id: int) -> None:
    """
    Hook called when a device transitions from online to offline status.
    
    This function is only triggered on the online→offline transition.
    Initial offline registration and repeated offline updates do not trigger this.
    """
    device = repository.get_device(device_id)
    if device is None:
        return
    
    message = f"Device {device['name']} ({device['ip_address']}) went offline"
    repository.save_alert(device_id, message)
```

**Key Design Principles:**

1. **Public Repository Methods Only**: Uses `repository.get_device()` and `repository.save_alert()`
   - Does NOT access `_devices` dictionary or `_alerts` list directly
   - Clean separation of concerns

2. **Stateless Function**: No side effects beyond alert storage
   - Pure function (inputs: repository, device_id; output: alert saved)
   - Testable and predictable

3. **UTC Timestamp Auto-generated**: Repository automatically adds timestamp
   - ISO 8601 format: `2026-11-30T06:45:07.381117`
   - No manual timestamp handling required

4. **Called Only on Online→Offline Transition**: Enforced by DeviceService
   - Initial offline registration: NO alert
   - Repeated offline updates: NO alert
   - Other transitions (online→online, offline→online): NO alert

---

## Test Results

### Test Scenario: Complete Alert Trigger Logic

**Repository State:** Clean (newly started server)

#### Step 1: Register Device Offline
- **Input:** `name="Device-Offline", status="offline"`
- **Action:** `POST /devices`
- **Result:** Device created with ID 1, status "offline"
- **Alert Created:** ❌ **NO** (expected behavior)
- **Reason:** Initial offline registration does not trigger alert

#### Step 2: Register Device Online
- **Input:** `name="Device-Online", status="online"`
- **Action:** `POST /devices`
- **Result:** Device created with ID 2, status "online"
- **Alert Created:** ❌ **NO** (expected behavior)
- **Reason:** Initial online registration does not trigger alert

#### Step 3: Transition Online → Offline
- **Input:** Device ID 2, `status="offline"`
- **Action:** `PATCH /devices/2/status`
- **Result:** Device status updated to "offline"
- **Alert Created:** ✅ **YES** (expected behavior)
- **Alert Details:**
  ```json
  {
    "device_id": 2,
    "message": "Device Device-Online (10.0.0.2) went offline",
    "timestamp": "2026-11-30T06:45:07.381117"
  }
  ```
- **Reason:** Online→offline transition detected, alert hook triggered

#### Step 4: Transition Offline → Online
- **Input:** Device ID 1, `status="online"`
- **Action:** `PATCH /devices/1/status`
- **Result:** Device status updated to "online"
- **Alert Created:** ❌ **NO** (expected behavior)
- **Reason:** Offline→online is not an offline transition

#### Step 5: Verify Alerts
- **Action:** `GET /alerts`
- **Result:** 1 alert in repository
- **Verification:** ✅ **PASSED**
  - Exactly 1 alert (from Step 3)
  - Alert message is clear and accurate
  - Timestamp is in UTC ISO 8601 format

---

## Alert Trigger Truth Table

| Initial Status | New Status | Transition | Alert Created | Reason |
|---|---|---|---|---|
| (new device) | online | Creation | ❌ No | Not a transition from online |
| (new device) | offline | Creation | ❌ No | Initial offline, not a transition |
| online | online | Update | ❌ No | No status change |
| online | offline | Update | ✅ **Yes** | Online→offline transition |
| offline | offline | Update | ❌ No | Repeated offline (no transition) |
| offline | online | Update | ❌ No | Offline→online (not offline transition) |
| offline | offline | Creation | ❌ No | Initial offline |

---

## Integration Points

### 1. DeviceService (device_service.py)

**Method:** `update_status(device_id: int, status_data: StatusUpdate)`

**Alert Trigger Logic:**
```python
old_status = old_device["status"]
updated_device = self.repository.update_status(device_id, status_data.status)

# Check for online-to-offline transition and trigger alert
if old_status == "online" and updated_device["status"] == "offline":
    create_offline_alert(self.repository, device_id)
```

**Responsibility:**
- Detects the transition
- Calls the event hook with correct parameters
- Passes the repository instance

### 2. InMemoryDeviceRepository (device_repository.py)

**Method:** `save_alert(device_id: int, message: str) -> Dict[str, Any]`

**Implementation:**
```python
def save_alert(self, device_id: int, message: str) -> Dict[str, Any]:
    alert = AlertEntity(device_id=device_id, message=message)
    self._alerts.append(alert)
    return deepcopy(alert.to_dict())
```

**Responsibilities:**
- Stores alert in `_alerts` list
- Automatically sets UTC timestamp
- Returns alert dictionary (not direct reference)

**Alert Retrieval:**
```python
def list_alerts(self, device_id: Optional[int] = None) -> List[Dict[str, Any]]:
    # Returns deep copies of alerts
    # Optionally filters by device_id
```

---

## API Response Examples

### Alert Creation (from online→offline transition)

**Request:**
```bash
PATCH /devices/2/status
Content-Type: application/json

{"status": "offline"}
```

**Response:**
```json
{
  "device_id": 2,
  "name": "Device-Online",
  "device_type": "switch",
  "ip_address": "10.0.0.2",
  "status": "offline",
  "created_at": "2026-11-30T06:44:01.000000",
  "updated_at": "2026-11-30T06:45:07.000000"
}
```

**Side Effect:** Alert saved to repository

### Alert Retrieval

**Request:**
```bash
GET /alerts
```

**Response:**
```json
[
  {
    "device_id": 2,
    "message": "Device Device-Online (10.0.0.2) went offline",
    "timestamp": "2026-11-30T06:45:07.381117"
  }
]
```

---

## Swagger UI Testing Instructions

### Quick Test (from README)

1. Open **http://localhost:8000/docs**

2. **POST /devices** - Register device online
   ```json
   {
     "name": "Switch-001",
     "device_type": "switch",
     "ip_address": "10.0.0.5",
     "status": "online"
   }
   ```
   - Response: 201, Device ID = 1

3. **PATCH /devices/1/status** - Change to offline
   ```json
   {"status": "offline"}
   ```
   - Response: 200, Status = "offline"
   - **Alert is created now!**

4. **PATCH /devices/1/status** - Change to offline again
   ```json
   {"status": "offline"}
   ```
   - Response: 200, Status = "offline"
   - **No new alert (repeated offline)**

5. **GET /alerts**
   - Response: 200, Array with 1 alert
   - Alert message: "Device Switch-001 (10.0.0.5) went offline"

### Detailed Testing Guide

See `SWAGGER_TESTING_GUIDE.md` for comprehensive step-by-step instructions with screenshots and troubleshooting.

---

## Testing with pytest

### Unit Test Example

```python
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.models import DeviceCreate, StatusUpdate

def test_offline_alert_on_transition():
    """Test that alert is created only on online→offline transition"""
    repo = InMemoryDeviceRepository()
    service = DeviceService(repo)
    
    # Register device as online
    device_data = DeviceCreate(
        name='Test-Device',
        device_type='router',
        ip_address='192.168.1.100',
        status='online'
    )
    device = service.register(device_data)
    assert device['status'] == 'online'
    
    # No alerts yet
    alerts = repo.list_alerts()
    assert len(alerts) == 0
    
    # Update to offline
    status_data = StatusUpdate(status='offline')
    updated = service.update_status(device['device_id'], status_data)
    assert updated['status'] == 'offline'
    
    # Alert should be created
    alerts = repo.list_alerts()
    assert len(alerts) == 1
    assert alerts[0]['device_id'] == device['device_id']
    assert 'went offline' in alerts[0]['message']
    
    # Update to offline again (no new alert)
    status_data2 = StatusUpdate(status='offline')
    updated2 = service.update_status(device['device_id'], status_data2)
    
    # Still only 1 alert
    alerts = repo.list_alerts()
    assert len(alerts) == 1
```

---

## Edge Cases Handled

1. **Device Not Found**
   - If device is deleted before alert hook runs, function returns gracefully
   - No error raised, no alert saved

2. **Duplicate Offline Updates**
   - Logic in `update_status()` prevents alert hook call
   - Only the first online→offline triggers the hook

3. **Multiple Devices**
   - Each device transition creates separate alert
   - Alert storage is per-device (device_id in alert)

4. **Race Conditions** (Low risk in single-threaded context)
   - Current implementation is thread-unsafe (in-memory storage)
   - Suitable for single server or development
   - Would need locks/transactions for production multi-threaded use

---

## Performance Characteristics

- **Alert Creation:** O(1) - append to list
- **Alert Retrieval:** O(n) - iterate through alerts (n = number of alerts)
- **Alert Filtering by Device:** O(n) - linear scan
- **Memory Usage:** Unbounded - alerts persist until server restart

**Production Considerations:**
- Implement pagination for large alert lists
- Add alert cleanup/archival
- Consider database storage with indexes
- Add alert retention policy

---

## Future Enhancements

1. **Alert Pagination**
   - `GET /alerts?page=1&limit=10`
   - Limit returned alerts

2. **Alert Filtering**
   - `GET /alerts?device_id=1`
   - Filter by device or time range

3. **Alert Acknowledgment**
   - Mark alerts as read/dismissed
   - Track acknowledgment timestamp

4. **Notifications**
   - Email alerts on offline
   - SMS notifications
   - Webhook integrations

5. **Alert Severity**
   - Classify alerts (critical, warning, info)
   - Route based on severity

6. **Persistence**
   - Save alerts to database
   - Query historical alerts
   - Trend analysis

---

## Conclusion

✅ **Step 6 Complete:**
- Offline alert hook fully implemented
- Alert trigger logic verified with comprehensive tests
- Only triggers on genuine online→offline transitions
- Initial offline registration and repeated updates correctly skip alert
- All 6 REST endpoints fully functional
- Ready for Swagger UI testing and further development

**Server Ready:** `http://localhost:8000/docs`
**Testing Guide:** See `SWAGGER_TESTING_GUIDE.md`
