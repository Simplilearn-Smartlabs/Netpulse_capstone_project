from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal, Union
from datetime import datetime
from ipaddress import IPv4Address, AddressValueError


class DeviceCreate(BaseModel):
    """Model for creating a new device"""
    device_id: Union[str, int] = Field(
        ...,
        description="Unique device identifier",
        json_schema_extra={
            "example": "RTR-101"
        }
    )
    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Device name",
        json_schema_extra={
            "example": "Branch Router"
        }
    )
    device_type: Literal["router", "switch", "server"] = Field(
        ...,
        description="Type of device",
        json_schema_extra={
            "example": "router"
        }
    )
    ip_address: str = Field(
        ...,
        description="IPv4 address of the device",
        json_schema_extra={
            "example": "192.168.10.1"
        }
    )
    status: Literal["online", "offline"] = Field(
        default="online",
        description="Device status",
        json_schema_extra={
            "example": "online"
        }
    )

    @field_validator("ip_address", mode="before")
    @classmethod
    def validate_ipv4(cls, v: str) -> str:
        """Validate that ip_address is a valid IPv4 address"""
        try:
            IPv4Address(v)
            return v
        except (AddressValueError, ValueError) as e:
            raise ValueError(f"Invalid IPv4 address: {v}") from e


class StatusUpdate(BaseModel):
    """Model for updating device status"""
    status: Literal["online", "offline"] = Field(
        ...,
        description="New device status",
        json_schema_extra={
            "example": "offline"
        }
    )


class DeviceResponse(BaseModel):
    """Complete device response model"""
    device_id: Union[str, int] = Field(..., description="Unique device identifier")
    name: str = Field(..., description="Device name")
    device_type: Literal["router", "switch", "server"] = Field(
        ..., description="Type of device"
    )
    ip_address: str = Field(..., description="IPv4 address of the device")
    status: Literal["online", "offline"] = Field(..., description="Device status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


class AlertResponse(BaseModel):
    """Alert response model for device events"""
    device_id: Union[str, int] = Field(..., description="ID of the device related to the alert")
    message: str = Field(..., min_length=1, max_length=512, description="Alert message")
    timestamp: datetime = Field(..., description="When the alert occurred")

    class Config:
        from_attributes = True
