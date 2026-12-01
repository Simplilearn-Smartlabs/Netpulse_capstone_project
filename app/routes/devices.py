from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Union
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceService,
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)
from app.models import DeviceCreate, StatusUpdate, DeviceResponse, AlertResponse

router = APIRouter()

# Shared in-memory repository instance
repository = InMemoryDeviceRepository()

# Service layer
device_service = DeviceService(repository)

# OpenAPI error response schemas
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


@router.post("/devices", response_model=DeviceResponse, status_code=201, responses={409: ERROR_409})
def create_device(device_data: DeviceCreate) -> Dict[str, Any]:
    """
    Register a new device.
    
    **Returns:**
    - **201 Created**: Device successfully registered
    - **409 Conflict**: Device with same ID or IP already exists
    """
    try:
        device = device_service.register(device_data)
        return device
    except DeviceAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/devices", response_model=List[DeviceResponse])
def list_devices() -> List[Dict[str, Any]]:
    """
    List all registered devices.
    
    **Returns:**
    - **200 OK**: Array of all devices (may be empty)
    """
    return device_service.list()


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
    try:
        return device_service.get(device_id)
    except DeviceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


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
    try:
        return device_service.update_status(device_id, status_data)
    except DeviceNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))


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
    return repository.list_alerts()


@router.get("/health")
def health_check() -> Dict[str, str]:
    """
    Health check endpoint.
    
    **Returns:**
    - **200 OK**: {"status": "ok"}
    """
    return {"status": "ok"}
