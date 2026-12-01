from enum import Enum
from datetime import datetime
from typing import Dict, Any, Optional


class EventType(str, Enum):
    """Event types in the system"""
    DEVICE_CREATED = "device_created"
    DEVICE_UPDATED = "device_updated"
    DEVICE_DELETED = "device_deleted"
    STATUS_CHANGED = "status_changed"


class Event:
    """Event model for system events"""
    
    def __init__(
        self,
        event_type: EventType,
        device_id: int,
        data: Dict[str, Any],
        timestamp: Optional[datetime] = None
    ):
        self.event_type = event_type
        self.device_id = device_id
        self.data = data
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary"""
        return {
            "event_type": self.event_type.value,
            "device_id": self.device_id,
            "data": self.data,
            "timestamp": self.timestamp.isoformat()
        }


class EventBus:
    """Simple in-memory event bus for publishing events"""
    
    def __init__(self):
        self._subscribers: Dict[EventType, list] = {}
    
    def subscribe(self, event_type: EventType, handler):
        """Subscribe to an event type"""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
    
    def publish(self, event: Event):
        """Publish an event to all subscribers"""
        if event.event_type in self._subscribers:
            for handler in self._subscribers[event.event_type]:
                handler(event)


# Global event bus instance
event_bus = EventBus()


def create_offline_alert(repository, device_id: int) -> None:
    """
    Hook called when a device transitions from online to offline status.
    
    This function is only triggered on the online→offline transition.
    Initial offline registration and repeated offline updates do not trigger this.
    
    Args:
        repository: InMemoryDeviceRepository instance
        device_id: ID of the device that went offline
    """
    device = repository.get_device(device_id)
    if device is None:
        return
    
    message = f"Device {device['name']} ({device['ip_address']}) went offline"
    repository.save_alert(device_id, message)

