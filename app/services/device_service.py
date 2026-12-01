from typing import Dict, Any, Optional, List, Union
from app.repositories.device_repository import InMemoryDeviceRepository
from app.models import DeviceCreate, StatusUpdate, DeviceResponse
from app.events import create_offline_alert


class DeviceAlreadyExistsError(Exception):
    """Raised when attempting to register a device that already exists"""
    pass


class DeviceNotFoundError(Exception):
    """Raised when a device cannot be found"""
    pass


class DeviceService:
    """Service layer for device business logic"""
    
    def __init__(self, repository: InMemoryDeviceRepository):
        """
        Initialize the service with a repository.
        
        Args:
            repository: InMemoryDeviceRepository instance for data access
        """
        self.repository = repository
    
    def register(self, device_data: DeviceCreate) -> Dict[str, Any]:
        """
        Register a new device.
        
        Args:
            device_data: DeviceCreate model with device information
        
        Returns:
            Dictionary representation of the created device
        
        Raises:
            DeviceAlreadyExistsError: If device with same ID or IP already exists
        """
        # Check if device ID already exists
        if self.repository.device_exists(device_data.device_id):
            raise DeviceAlreadyExistsError(
                f"Device with ID {device_data.device_id} already exists"
            )
        
        # Check for duplicate IP address
        existing_devices = self.repository.list_devices()
        for device in existing_devices:
            if device["ip_address"] == device_data.ip_address:
                raise DeviceAlreadyExistsError(
                    f"Device with IP address {device_data.ip_address} already exists"
                )
        
        return self.repository.add_device(
            device_id=device_data.device_id,
            name=device_data.name,
            device_type=device_data.device_type,
            ip_address=device_data.ip_address,
            status=device_data.status
        )
    
    def list(self) -> List[Dict[str, Any]]:
        """
        List all registered devices.
        
        Returns:
            List of device dictionaries
        """
        return self.repository.list_devices()
    
    def get(self, device_id: Union[str, int]) -> Dict[str, Any]:
        """
        Get a device by ID.
        
        Args:
            device_id: ID of the device to retrieve
        
        Returns:
            Dictionary representation of the device
        
        Raises:
            DeviceNotFoundError: If device does not exist
        """
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device with ID {device_id} not found")
        return device
    
    def update_status(self, device_id: Union[str, int], status_data: StatusUpdate) -> Dict[str, Any]:
        """
        Update the status of a device.
        
        Args:
            device_id: ID of the device to update
            status_data: StatusUpdate model with new status
        
        Returns:
            Dictionary representation of the updated device
        
        Raises:
            DeviceNotFoundError: If device does not exist
        """
        old_device = self.repository.get_device(device_id)
        if old_device is None:
            raise DeviceNotFoundError(f"Device with ID {device_id} not found")
        
        old_status = old_device["status"]
        updated_device = self.repository.update_status(device_id, status_data.status)
        
        if updated_device is None:
            raise DeviceNotFoundError(f"Device with ID {device_id} not found")
        
        # Check for online-to-offline transition and trigger alert
        if old_status == "online" and updated_device["status"] == "offline":
            create_offline_alert(self.repository, device_id)
        
        return updated_device
