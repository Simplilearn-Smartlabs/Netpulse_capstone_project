# Step 7: Review the API Contract - Implementation Details

## Task Summary

**Objective**: Review the API contract (OpenAPI specification) and understand how FastAPI automatically generates Swagger documentation from code.

**Completed**:
1. ✅ Added Swagger examples to `DeviceCreate` and `StatusUpdate` models
2. ✅ Documented HTTP 404 and 409 error responses in routes
3. ✅ Explained how FastAPI creates `/openapi.json`

---

## Changes Made

### 1. Swagger Examples Added (app/models.py)

#### DeviceCreate Model
```python
class DeviceCreate(BaseModel):
    device_id: Union[str, int] = Field(
        ...,
        description="Unique device identifier",
        json_schema_extra={"example": "RTR-101"}  # ← Example added
    )
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Device name",
        json_schema_extra={"example": "Branch Router"}  # ← Example added
    )
    device_type: Literal["router", "switch", "server"] = Field(
        ...,
        description="Type of device",
        json_schema_extra={"example": "router"}  # ← Example added
    )
    ip_address: str = Field(
        ...,
        description="IPv4 address of the device",
        json_schema_extra={"example": "192.168.10.1"}  # ← Example added
    )
    status: Literal["online", "offline"] = Field(
        default="online",
        description="Device status",
        json_schema_extra={"example": "online"}  # ← Example added
    )
```

#### StatusUpdate Model
```python
class StatusUpdate(BaseModel):
    status: Literal["online", "offline"] = Field(
        ...,
        description="New device status",
        json_schema_extra={"example": "offline"}  # ← Example added
    )
```

**Key Point**: Examples are added via `json_schema_extra` parameter, which does NOT change field names or validation rules.

---

### 2. Error Response Documentation (app/routes/devices.py)

#### Error Response Schemas
```python
ERROR_409 = {
    "description": "Conflict",
    "content": {
        "application/json": {
            "example": {"detail": "Device with ID RTR-101 already exists"}
        }
    }
}

ERROR_404 = {
    "description": "Not Found",
    "content": {
        "application/json": {
            "example": {"detail": "Device with ID RTR-101 not found"}
        }
    }
}
```

#### Routes with Error Documentation

**POST /devices (409 Conflict)**
```python
@router.post("/devices", response_model=DeviceResponse, status_code=201, responses={409: ERROR_409})
def create_device(device_data: DeviceCreate) -> Dict[str, Any]:
    """
    Register a new device.
    
    **Returns:**
    - **201 Created**: Device successfully registered
    - **409 Conflict**: Device with same ID or IP already exists
    """
```

**GET /devices/{device_id} (404 Not Found)**
```python
@router.get("/devices/{device_id}", response_model=DeviceResponse, responses={404: ERROR_404})
def get_device(device_id: Union[str, int]) -> Dict[str, Any]:
    """
    Get a device by ID.
    
    **Parameters:**
    - **device_id**: Unique device identifier (string or integer)
    
    **Returns:**
    - **200 OK**: Complete device object
    - **404 Not Found**: Device with given ID does not exist
    """
```

**PATCH /devices/{device_id}/status (404 Not Found)**
```python
@router.patch("/devices/{device_id}/status", response_model=DeviceResponse, responses={404: ERROR_404})
def update_device_status(device_id: Union[str, int], status_data: StatusUpdate) -> Dict[str, Any]:
    """
    Update the status of a device.
    
    **Parameters:**
    - **device_id**: Unique device identifier (string or integer)
    
    **Request Body:**
    - **status**: New status ("online" or "offline")
    
    **Behavior:**
    - If device transitions from online to offline, an alert is automatically created
    - Repeated offline updates do not create additional alerts
    - Initial offline registration does not create an alert
    
    **Returns:**
    - **200 OK**: Updated device object with new status
    - **404 Not Found**: Device with given ID does not exist
    """
```

**GET /alerts (Alert Trigger Documentation)**
```python
@router.get("/alerts", response_model=List[AlertResponse])
def list_alerts() -> List[Dict[str, Any]]:
    """
    List all alerts in the system.
    
    **Alert Trigger Rules:**
    - Alert created: Device transitions from online to offline (first time only)
    - Alert NOT created: Device already offline and status set to offline again
    - Alert NOT created: Device initially registered as offline
    - Alert NOT created: Device transitions from offline to online
    
    **Returns:**
    - **200 OK**: Array of all alerts (may be empty)
    """
```

---

## How FastAPI Creates /openapi.json

### Step 1: Route Analysis
FastAPI reads all route decorators:
```python
@router.post("/devices", response_model=DeviceResponse, status_code=201, responses={409: ERROR_409})
```

Extracts:
- **Path**: `/devices`
- **Method**: `post`
- **Request Model**: `DeviceCreate`
- **Response Model**: `DeviceResponse`
- **Status Code**: `201`
- **Error Responses**: `{409: ERROR_409}`

### Step 2: Model Schema Generation
FastAPI analyzes Pydantic models:
```python
class DeviceCreate(BaseModel):
    device_id: Union[str, int] = Field(
        ...,
        description="Unique device identifier",
        json_schema_extra={"example": "RTR-101"}
    )
```

Generates JSON Schema:
```json
{
  "type": "object",
  "properties": {
    "device_id": {
      "anyOf": [{"type": "string"}, {"type": "integer"}],
      "description": "Unique device identifier",
      "example": "RTR-101",
      "title": "Device Identifier"
    }
  },
  "required": ["device_id"]
}
```

### Step 3: Type Information Extraction
FastAPI extracts from function signatures:
```python
def get_device(device_id: Union[str, int]) -> Dict[str, Any]:
```

Knows:
- **Parameter name**: `device_id`
- **Type**: `Union[str, int]`
- **Location**: Path (from URL pattern)

### Step 4: Documentation Parsing
FastAPI extracts from docstrings:
```python
def create_device(device_data: DeviceCreate) -> Dict[str, Any]:
    """
    Register a new device.
    
    **Returns:**
    - **201 Created**: Device successfully registered
    - **409 Conflict**: Device with same ID or IP already exists
    """
```

Parses:
- **Summary**: "Register a new device"
- **Description**: Full docstring (supports Markdown)

### Step 5: OpenAPI Assembly
FastAPI combines everything:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Netpulse Device Management",
    "version": "1.0.0"
  },
  "paths": {
    "/devices": {
      "post": {
        "summary": "Register a new device",
        "operationId": "create_device_devices_post",
        "requestBody": {
          "content": {
            "application/json": {
              "schema": {"$ref": "#/components/schemas/DeviceCreate"}
            }
          },
          "required": true
        },
        "responses": {
          "201": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {"$ref": "#/components/schemas/DeviceResponse"}
              }
            }
          },
          "409": {
            "description": "Conflict",
            "content": {
              "application/json": {
                "example": {"detail": "Device with ID RTR-101 already exists"}
              }
            }
          }
        }
      }
    },
    "/devices/{device_id}": {
      "get": {
        "summary": "Get a device by ID",
        "operationId": "get_device_devices__device_id__get",
        "parameters": [
          {
            "name": "device_id",
            "in": "path",
            "required": true,
            "schema": {"anyOf": [{"type": "string"}, {"type": "integer"}]}
          }
        ],
        "responses": {
          "200": {
            "description": "Successful Response",
            "content": {
              "application/json": {
                "schema": {"$ref": "#/components/schemas/DeviceResponse"}
              }
            }
          },
          "404": {
            "description": "Not Found",
            "content": {
              "application/json": {
                "example": {"detail": "Device with ID RTR-101 not found"}
              }
            }
          }
        }
      }
    }
  },
  "components": {
    "schemas": {
      "DeviceCreate": {
        "type": "object",
        "properties": {
          "device_id": {
            "anyOf": [{"type": "string"}, {"type": "integer"}],
            "description": "Unique device identifier",
            "example": "RTR-101"
          },
          "name": {
            "type": "string",
            "minLength": 1,
            "maxLength": 255,
            "description": "Device name",
            "example": "Branch Router"
          },
          "device_type": {
            "enum": ["router", "switch", "server"],
            "type": "string",
            "description": "Type of device",
            "example": "router"
          },
          "ip_address": {
            "type": "string",
            "description": "IPv4 address of the device",
            "example": "192.168.10.1"
          },
          "status": {
            "enum": ["online", "offline"],
            "type": "string",
            "default": "online",
            "description": "Device status",
            "example": "online"
          }
        },
        "required": ["device_id", "name", "device_type", "ip_address"]
      }
    }
  }
}
```

### Step 6: Generation Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Application                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐    │
│  │ Routes         │  │ Models         │  │ Docstrings     │    │
│  │                │  │                │  │                │    │
│  │ @router.post   │  │ class Device   │  │ """Register    │    │
│  │ response_model │  │   device_id    │  │ a new device"""│    │
│  │ status_code    │  │   description  │  │                │    │
│  │ responses      │  │   example      │  │ **Returns:**   │    │
│  └────────────────┘  │   validation   │  │ - **201**      │    │
│           │          └────────────────┘  │ - **409**      │    │
│           │                  │            └────────────────┘    │
│           └──────────────────┴────────────────┬─────────────────┘
│                              ↓                │
│                        ┌──────────────────────┘
│                        ↓
│                  FastAPI Core
│         (OpenAPI Specification Generator)
│                        ↓
│        ┌───────────────┼───────────────┐
│        ↓               ↓               ↓
│  /openapi.json   Swagger UI         ReDoc
│   (JSON)        (Interactive)      (HTML)
│
└─────────────────────────────────────────────────────────────────┘
```

---

## Viewing the API Contract

### 1. Swagger UI (Interactive)
**URL**: `http://localhost:8000/docs`

**Features**:
- ✅ Interactive endpoint testing
- ✅ Request body examples (auto-filled)
- ✅ Response examples
- ✅ Error response examples
- ✅ Parameter documentation
- ✅ "Try it out" button for each endpoint

**What You'll See**:
- POST /devices: Shows DeviceCreate example with all fields
- PATCH /devices/{id}/status: Shows StatusUpdate example
- Expandable 409/404 error sections with examples
- Full field validation rules

### 2. ReDoc (Alternative Documentation)
**URL**: `http://localhost:8000/redoc`

**Features**:
- Read-only API documentation
- Beautiful sidebar navigation
- Better for printing/export
- Markdown rendering

### 3. Raw OpenAPI JSON
**URL**: `http://localhost:8000/openapi.json`

**Features**:
- Machine-readable specification
- Can be imported into API clients
- Used by code generation tools
- Version: 3.1.0 (OpenAPI standard)

---

## Verification: Examples in Swagger

### DeviceCreate Example
When you click "Try it out" on POST /devices, you'll see:
```json
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

### StatusUpdate Example
When you click "Try it out" on PATCH /devices/{device_id}/status, you'll see:
```json
{
  "status": "offline"
}
```

### Error Examples
When you scroll to responses section for POST /devices:
```
409 Response
{
  "detail": "Device with ID RTR-101 already exists"
}
```

---

## Summary of Step 7

| Component | Implementation |
|-----------|-----------------|
| **Swagger Examples** | Added via `json_schema_extra={"example": value}` in Pydantic Field |
| **HTTP Status Codes** | Defined via `status_code=201` in route decorator |
| **Error Responses** | Documented via `responses={409: ERROR_409, 404: ERROR_404}` |
| **Error Examples** | Included in error response schema dictionary |
| **Field Validation** | Extracted from Pydantic (min_length, Literal, etc.) |
| **Field Descriptions** | From `description` parameter in Field() |
| **Endpoint Documentation** | From docstrings (Markdown supported) |
| **OpenAPI Spec** | Automatically generated at `/openapi.json` |
| **Swagger UI** | Automatically served at `/docs` |
| **ReDoc** | Automatically served at `/redoc` |

---

## Key Insights

### 1. Zero Configuration Required
FastAPI automatically creates OpenAPI spec from code—no manual YAML/JSON needed.

### 2. Single Source of Truth
One piece of code (Pydantic model) generates:
- Request validation
- Response serialization
- OpenAPI schema
- Swagger examples
- Type hints for IDE

### 3. Examples Enhance Documentation
Adding `json_schema_extra={"example": value}` makes Swagger UI more helpful without changing code logic.

### 4. Error Responses are Explicit
Using `responses={409: ERROR_409}` documents exactly when each error occurs and shows examples.

### 5. Markdown in Docstrings
FastAPI parses Markdown in docstrings, allowing rich documentation:
```python
"""
Register a new device.

**Parameters:**
- **device_id**: Unique identifier

**Returns:**
- **201 Created**: Device registered
- **409 Conflict**: Device already exists
"""
```

---

## Next Steps

1. ✅ Open `http://localhost:8000/docs`
2. ✅ Click "Try it out" on POST /devices
3. ✅ Verify example JSON is pre-filled
4. ✅ Scroll down to see 409 error example
5. ✅ Click "Try it out" on PATCH endpoint
6. ✅ Verify StatusUpdate example is pre-filled
7. ✅ View full OpenAPI spec at `/openapi.json`

---

## 🎓 Learning Outcomes

After Step 7, you understand:

✅ What OpenAPI/Swagger specification is  
✅ How FastAPI generates it automatically  
✅ How to add examples to Pydantic models  
✅ How to document error responses  
✅ How HTTP status codes appear in Swagger  
✅ How validation rules are documented  
✅ How to view and interact with generated docs  
✅ How API contracts work in practice  

**Complete Netpulse implementation with fully documented API contract!** 🎉
