"""Domain exceptions for device management."""


class DeviceError(Exception):
    """Base exception for device-related errors."""
    pass


class DeviceAlreadyExistsError(DeviceError):
    """Raised when attempting to register a device with duplicate ID or IP address."""
    pass


class DeviceNotFoundError(DeviceError):
    """Raised when attempting to access or modify a non-existent device."""
    pass
