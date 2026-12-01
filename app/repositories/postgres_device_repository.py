"""PostgreSQL-based device repository implementation."""
from datetime import datetime
from typing import Optional
import uuid
from app.models import DeviceCreate, AlertResponse


class PostgreSQLDeviceRepository:
    """Device repository backed by PostgreSQL.
    
    This repository implements the same interface as InMemoryDeviceRepository
    but persists data to PostgreSQL. Business logic and tests remain unchanged.
    """

    def __init__(self, connection_pool):
        """Initialize repository with database connection pool.
        
        Args:
            connection_pool: psycopg2 connection pool for database access
        """
        self.pool = connection_pool

    def add_device(self, device: DeviceCreate) -> dict:
        """Add a new device to the database.
        
        Args:
            device: Device creation model with validated fields
            
        Returns:
            Dictionary with added device (id, name, device_type, ip_address, status)
            
        Raises:
            ValueError: If device_id or ip_address already exists
        """
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    """INSERT INTO devices (device_id, name, device_type, ip_address, status)
                       VALUES (%s, %s, %s, %s, %s)
                       RETURNING device_id, name, device_type, ip_address, status""",
                    (
                        device.device_id,
                        device.name,
                        device.device_type,
                        device.ip_address,
                        device.status,
                    ),
                )
                result = cursor.fetchone()
                conn.commit()
                
                return {
                    "device_id": result[0],
                    "name": result[1],
                    "device_type": result[2],
                    "ip_address": result[3],
                    "status": result[4],
                }
            except Exception as e:
                conn.rollback()
                if "device_id" in str(e).lower():
                    raise ValueError(f"Device ID {device.device_id} already exists")
                if "ip_address" in str(e).lower():
                    raise ValueError(f"IP address {device.ip_address} already in use")
                raise
            finally:
                cursor.close()
        finally:
            self.pool.putconn(conn)

    def list_devices(self) -> list:
        """Get all devices from the database.
        
        Returns:
            List of device dictionaries, empty if none exist
        """
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT device_id, name, device_type, ip_address, status FROM devices ORDER BY device_id"
                )
                rows = cursor.fetchall()
                return [
                    {
                        "device_id": row[0],
                        "name": row[1],
                        "device_type": row[2],
                        "ip_address": row[3],
                        "status": row[4],
                    }
                    for row in rows
                ]
            finally:
                cursor.close()
        finally:
            self.pool.putconn(conn)

    def get_device(self, device_id) -> Optional[dict]:
        """Get a single device by ID.
        
        Args:
            device_id: Device identifier (string or integer)
            
        Returns:
            Device dictionary if found, None otherwise
        """
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT device_id, name, device_type, ip_address, status FROM devices WHERE device_id = %s",
                    (str(device_id),),
                )
                row = cursor.fetchone()
                if row is None:
                    return None
                return {
                    "device_id": row[0],
                    "name": row[1],
                    "device_type": row[2],
                    "ip_address": row[3],
                    "status": row[4],
                }
            finally:
                cursor.close()
        finally:
            self.pool.putconn(conn)

    def update_status(self, device_id, new_status: str) -> dict:
        """Update device status and return previous status.
        
        Args:
            device_id: Device identifier
            new_status: New status value (online/offline)
            
        Returns:
            Dictionary with device_id, old_status, new_status
            
        Raises:
            ValueError: If device not found
        """
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT status FROM devices WHERE device_id = %s",
                    (str(device_id),),
                )
                row = cursor.fetchone()
                if row is None:
                    raise ValueError(f"Device {device_id} not found")
                
                old_status = row[0]
                
                cursor.execute(
                    "UPDATE devices SET status = %s WHERE device_id = %s",
                    (new_status, str(device_id)),
                )
                conn.commit()
                
                return {
                    "device_id": str(device_id),
                    "old_status": old_status,
                    "new_status": new_status,
                }
            finally:
                cursor.close()
        finally:
            self.pool.putconn(conn)

    def save_alert(self, device_id, message: str, timestamp: datetime) -> dict:
        """Save an alert to the database.
        
        Args:
            device_id: Device identifier
            message: Alert message
            timestamp: UTC timestamp of alert
            
        Returns:
            Dictionary with alert_id, device_id, message, timestamp
        """
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                alert_id = str(uuid.uuid4())
                cursor.execute(
                    """INSERT INTO alerts (alert_id, device_id, message, timestamp)
                       VALUES (%s, %s, %s, %s)
                       RETURNING alert_id, device_id, message, timestamp""",
                    (alert_id, str(device_id), message, timestamp),
                )
                result = cursor.fetchone()
                conn.commit()
                
                return {
                    "alert_id": result[0],
                    "device_id": result[1],
                    "message": result[2],
                    "timestamp": result[3].isoformat(),
                }
            finally:
                cursor.close()
        finally:
            self.pool.putconn(conn)

    def list_alerts(self) -> list:
        """Get all alerts from the database.
        
        Returns:
            List of alert dictionaries, empty if none exist
        """
        conn = self.pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "SELECT device_id, message, timestamp FROM alerts ORDER BY timestamp DESC"
                )
                rows = cursor.fetchall()
                return [
                    {
                        "device_id": row[0],
                        "message": row[1],
                        "timestamp": row[2].isoformat(),
                    }
                    for row in rows
                ]
            finally:
                cursor.close()
        finally:
            self.pool.putconn(conn)
