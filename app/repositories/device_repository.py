from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from copy import deepcopy


class DeviceEntity:
    """In-memory device entity"""
    
    def __init__(
        self,
        device_id: Union[str, int],
        name: str,
        device_type: str,
        ip_address: str,
        status: str,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.device_id = device_id
        self.name = name
        self.device_type = device_type
        self.ip_address = ip_address
        self.status = status
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary"""
        return {
            "device_id": self.device_id,
            "name": self.name,
            "device_type": self.device_type,
            "ip_address": self.ip_address,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class AlertEntity:
    """In-memory alert entity"""
    
    def __init__(
        self,
        device_id: Union[str, int],
        message: str,
        timestamp: Optional[datetime] = None
    ):
        self.device_id = device_id
        self.message = message
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary"""
        return {
            "device_id": self.device_id,
            "message": self.message,
            "timestamp": self.timestamp
        }


class InMemoryDeviceRepository:
    """In-memory repository for managing devices and alerts"""
    
    def __init__(self):
        self._devices: Dict[Union[str, int], DeviceEntity] = {}
        self._alerts: List[AlertEntity] = []
    
    def add_device(
        self,
        device_id: Union[str, int],
        name: str,
        device_type: str,
        ip_address: str,
        status: str = "online"
    ) -> Dict[str, Any]:
        """
        Add a new device to the repository.
        
        Args:
            device_id: Unique device identifier (user-provided)
            name: Device name
            device_type: Type of device (router, switch, server)
            ip_address: IPv4 address
            status: Device status (online/offline), defaults to online
        
        Returns:
            Dictionary representation of the created device
        """
        device = DeviceEntity(
            device_id=device_id,
            name=name,
            device_type=device_type,
            ip_address=ip_address,
            status=status
        )
        self._devices[device_id] = device
        return device.to_dict()
    
    def get_device(self, device_id: Union[str, int]) -> Optional[Dict[str, Any]]:
        """
        Retrieve a device by ID.
        
        Args:
            device_id: ID of the device to retrieve
        
        Returns:
            Dictionary representation of the device, or None if not found
        """
        device = self._devices.get(device_id)
        if device is None:
            return None
        return deepcopy(device.to_dict())
    
    def list_devices(self) -> List[Dict[str, Any]]:
        """
        Retrieve all devices.
        
        Returns:
            List of device dictionaries
        """
        return [deepcopy(device.to_dict()) for device in self._devices.values()]
    
    def device_exists(self, device_id: Union[str, int]) -> bool:
        """
        Check if a device exists.
        
        Args:
            device_id: ID of the device to check
        
        Returns:
            True if device exists, False otherwise
        """
        return device_id in self._devices
    
    def update_status(self, device_id: Union[str, int], status: str) -> Optional[Dict[str, Any]]:
        """
        Update the status of a device.
        
        Args:
            device_id: ID of the device to update
            status: New status (online/offline)
        
        Returns:
            Dictionary representation of the updated device, or None if not found
        """
        device = self._devices.get(device_id)
        if device is None:
            return None
        
        device.status = status
        device.updated_at = datetime.utcnow()
        return deepcopy(device.to_dict())
    
    def save_alert(self, device_id: Union[str, int], message: str) -> Dict[str, Any]:
        """
        Save an alert related to a device.
        
        Args:
            device_id: ID of the device related to the alert
            message: Alert message
        
        Returns:
            Dictionary representation of the saved alert
        """
        alert = AlertEntity(device_id=device_id, message=message)
        self._alerts.append(alert)
        return deepcopy(alert.to_dict())
    
    def list_alerts(self, device_id: Optional[Union[str, int]] = None) -> List[Dict[str, Any]]:
        """
        Retrieve alerts, optionally filtered by device ID.
        
        Args:
            device_id: Optional device ID to filter alerts
        
        Returns:
            List of alert dictionaries
        """
        alerts = self._alerts
        if device_id is not None:
            alerts = [a for a in alerts if a.device_id == device_id]
        
        return [deepcopy(alert.to_dict()) for alert in alerts]
