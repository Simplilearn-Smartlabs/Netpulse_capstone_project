# Step 9: Database Integration - Quick Reference

## 🎯 60-Second Summary

**Before**: Only in-memory storage (data lost on restart)
**After**: Choose in-memory OR PostgreSQL based on environment

```python
# ZERO changes to service or routes!
repository = get_repository()  # In-memory or PostgreSQL
service = DeviceService(repository)
# Same code works for both!
```

---

## 🗂️ Files Created

| File | Purpose |
|------|---------|
| `app/repositories/postgres_device_repository.py` | PostgreSQL implementation of repository interface |
| `app/database_config.py` | Connection pool, schema initialization |
| `database_schema.sql` | Tables, constraints, indexes |
| `app/main_with_db.py` | Startup logic choosing repository by environment |
| `requirements_with_postgres.txt` | Add psycopg2-binary for DB support |
| `tests/test_postgres_integration.py` | Integration tests with PostgreSQL |

---

## 🚀 Setup (3 Steps)

### 1. Install PostgreSQL Driver
```bash
pip install psycopg2-binary==2.9.9
```

### 2. Create Database
```bash
createdb netpulse
createdb netpulse_test  # for testing
```

### 3. Set Environment & Run
```bash
# Development (in-memory, default)
python -m uvicorn app.main:app --reload

# Production (PostgreSQL)
export ENVIRONMENT=production
export DATABASE_URL="postgresql://user:pass@localhost/netpulse"
python -m uvicorn app.main_with_db:app
```

---

## 🔄 Architecture

### Layered Design

```
Routes (HTTP)
    ↓
DeviceService (Business Logic) ← No database knowledge!
    ↓
Repository Interface
    ↓
    ├─ InMemoryDeviceRepository (Dev/Test)
    └─ PostgreSQLDeviceRepository (Production)
```

### Why This Works

| Layer | Responsibility | Can Change Without Affecting Others? |
|-------|-----------------|--------------------------------------|
| Routes | HTTP handling | Service exists independently ✅ |
| Service | Business rules | Yes! Repository is injected ✅ |
| Repository | Storage abstraction | Yes! Service doesn't care ✅ |
| Storage | Data persistence | Completely pluggable ✅ |

---

## 💾 Database Schema

### Devices Table
```sql
device_id       TEXT PRIMARY KEY
name            TEXT NOT NULL
device_type     TEXT (router/switch/server)
ip_address      TEXT UNIQUE
status          TEXT (online/offline)
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

### Alerts Table
```sql
alert_id        UUID PRIMARY KEY
device_id       TEXT REFERENCES devices
message         TEXT
timestamp       TIMESTAMP
created_at      TIMESTAMP
```

### Constraints
- ✅ `device_id` is unique (PRIMARY KEY)
- ✅ `ip_address` is unique (can't duplicate)
- ✅ Foreign key: alert → device (referential integrity)
- ✅ Cascade delete: device deleted → alerts deleted
- ✅ Check constraint: status ∈ {online, offline}

---

## 🧪 Testing

### Unit Tests (InMemory)
```bash
# 22 tests with in-memory repository
python -m pytest -q tests/test_device_service.py

# Result: 22 passed in 1.19s
```

### Integration Tests (PostgreSQL)
```bash
# Tests with real PostgreSQL
export TEST_DATABASE_URL="postgresql://user:pass@localhost/netpulse_test"
python -m pytest -v tests/test_postgres_integration.py
```

**Key Insight**: Same business logic tests, different repositories!

---

## 🎯 Dependency Injection Pattern

### Before (Tight Coupling)
```python
# ❌ Bad
class DeviceService:
    def __init__(self):
        self.db = psycopg2.connect("postgresql://...")  # Hardcoded!
        
    # Can only work with PostgreSQL
    # Can't test without database
    # Hard to swap implementations
```

### After (Loose Coupling)
```python
# ✅ Good
class DeviceService:
    def __init__(self, repository):  # Injected!
        self.repository = repository
        
    # Works with ANY repository
    # Easy to test with mocks
    # Easy to swap implementations
```

---

## 🔄 Repository Interface

Both `InMemoryDeviceRepository` and `PostgreSQLDeviceRepository` implement:

```python
# Add device
def add_device(self, device: DeviceCreate) -> dict:
    # Returns: {device_id, name, device_type, ip_address, status}
    # Raises: DeviceAlreadyExistsError if duplicate

# List all
def list_devices(self) -> list:
    # Returns: list of device dicts

# Get single
def get_device(self, device_id) -> Optional[dict]:
    # Returns: device dict or None

# Update status
def update_status(self, device_id, new_status) -> dict:
    # Returns: {device_id, old_status, new_status}
    # Raises: DeviceNotFoundError if not found

# Save alert
def save_alert(self, device_id, message, timestamp) -> dict:
    # Returns: {device_id, message, timestamp}

# List alerts
def list_alerts(self) -> list:
    # Returns: list of alert dicts
```

**Service calls only these methods - never implementation details!**

---

## 📋 Configuration

### Environment Variables

```bash
# Development (default, in-memory)
# No variables needed!

# Production (PostgreSQL)
export ENVIRONMENT=production
export DATABASE_URL="postgresql://user:password@host:5432/netpulse"

# Testing (PostgreSQL)
export TEST_DATABASE_URL="postgresql://user:password@localhost:5432/netpulse_test"
```

### Logic in `app/main_with_db.py`

```python
def get_repository():
    env = os.getenv("ENVIRONMENT", "development")
    db_url = os.getenv("DATABASE_URL")
    
    if env == "production" and db_url:
        # Production: PostgreSQL
        return PostgreSQLDeviceRepository(create_connection_pool(db_url))
    else:
        # Development/Testing: In-Memory
        return InMemoryDeviceRepository()
```

---

## ✅ Error Handling

Both repositories raise identical exceptions:

| Error | When | HTTP Code |
|-------|------|-----------|
| `DeviceAlreadyExistsError` | Duplicate device_id or ip_address | 409 |
| `DeviceNotFoundError` | Device not found | 404 |

**Result**: Routes don't change, error handling is consistent!

---

## 🚀 Real-World Workflow

### Week 1: Development
```bash
# No DATABASE_URL → In-memory
python -m uvicorn app.main:app --reload

# Fast, instant testing
# Perfect for prototyping
```

### Week 2: Integration Testing
```bash
# Set DATABASE_URL → PostgreSQL
export DATABASE_URL="postgresql://localhost/netpulse_test"
python -m pytest tests/test_postgres_integration.py

# Verify data persistence
# Test database constraints
```

### Week 3: Production Deployment
```bash
# Set environment + DATABASE_URL
export ENVIRONMENT=production
export DATABASE_URL="postgresql://prod-db/netpulse"
python -m uvicorn app.main_with_db:app

# SAME service code!
# SAME routes!
# SAME business logic!
# Only repository changed!
```

---

## 🔧 Adding Another Repository

### Example: SQLite

```python
class SQLiteDeviceRepository:
    def __init__(self, path: str):
        self.conn = sqlite3.connect(path)
    
    def add_device(self, device): ...
    def list_devices(self): ...
    # ... rest of interface
```

### Update Configuration

```python
def get_repository():
    if os.getenv("ENVIRONMENT") == "sqlite":
        return SQLiteDeviceRepository("./devices.db")
    elif os.getenv("ENVIRONMENT") == "production":
        return PostgreSQLDeviceRepository(...)
    else:
        return InMemoryDeviceRepository()
```

### Tests Still Pass

```bash
# Same 22 tests with ANY repository!
python -m pytest tests/test_device_service.py
```

---

## 📊 Performance Comparison

| Operation | In-Memory | PostgreSQL |
|-----------|-----------|------------|
| Register device | <1ms | 10-20ms |
| List 1000 devices | 2ms | 50-100ms |
| Find device | <1ms | 10-20ms |
| Create alert | <1ms | 15-30ms |

**Trade-off**: Slower per operation, but persistent + scalable!

---

## 🔐 Security Checklist

- ✅ Database URL in environment variables only
- ✅ Connection pooling enabled (psycopg2.pool)
- ✅ Parameterized queries (SQL injection prevention)
- ✅ Foreign key constraints (referential integrity)
- ✅ Check constraints (enum validation)
- ✅ No hardcoded credentials in code
- ✅ Separate database user for application
- ✅ Enable SSL/TLS for remote connections

---

## 🎓 Key Concepts

### Repository Pattern
Abstracts storage away from business logic. Service doesn't know or care if data is in RAM or database.

### Dependency Injection
Service receives dependencies (repository) rather than creating them. Enables loose coupling and easy testing.

### Interface Contract
Both repositories implement the same public methods. Service and routes only use these methods, never implementation details.

### Configuration Over Code
Environment variables determine which repository to use. No code changes needed for different deployments.

---

## ✅ Verification Checklist

After implementing Step 9:

- [ ] PostgreSQL repository created and implements all 6 methods
- [ ] Database configuration handles connection pooling
- [ ] Schema includes devices + alerts tables with constraints
- [ ] Updated main.py chooses repository by environment
- [ ] Integration tests prove both implementations work
- [ ] All 22 existing unit tests still pass
- [ ] Error handling identical for both repositories
- [ ] Environment variables documented
- [ ] Requirements.txt updated with psycopg2-binary
- [ ] Can deploy in-memory OR PostgreSQL with one env variable

---

## 🚀 Next Steps

After Step 9, you can:
- ✅ Deploy to production with PostgreSQL
- ✅ Share data across multiple server instances
- ✅ Query historical data with SQL
- ✅ Create backups
- ✅ Scale horizontally (multiple API servers, one database)
- ✅ Add another repository implementation anytime (SQLite, MySQL, MongoDB, etc.)

**Without changing a single line of business logic!**

---

## 📚 Documentation Files

- **STEP_9_DATABASE_INTEGRATION.md** (Full guide, 20KB+)
- **STEP_9_QUICK_REFERENCE.md** (This file)
- **tests/test_postgres_integration.py** (Working examples)
- **database_schema.sql** (Complete schema)
- **app/database_config.py** (Configuration code)
