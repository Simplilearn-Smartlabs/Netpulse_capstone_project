"""
Unit tests for DeviceService layer.

Tests the business logic without dependencies on HTTP, database, or external services.
Each test gets a fresh InMemoryDeviceRepository and DeviceService instance.
"""

import pytest
from datetime import datetime
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceService,
    DeviceAlreadyExistsError,
    DeviceNotFoundError
)
from app.models import DeviceCreate, StatusUpdate


@pytest.fixture
def repository():
    """Fresh in-memory repository for each test."""
    return InMemoryDeviceRepository()


@pytest.fixture
def service(repository):
    """Fresh service instance with repository for each test."""
    return DeviceService(repository)


class TestDeviceRegistration:
    """Test device registration logic."""

    def test_register_device_success(self, service):
        """Should register a new device successfully."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        result = service.register(device_data)

        assert result["device_id"] == "RTR-101"
        assert result["name"] == "Branch Router"
        assert result["device_type"] == "router"
        assert result["ip_address"] == "192.168.10.1"
        assert result["status"] == "online"
        assert result["created_at"] is not None
        assert result["updated_at"] is not None

    def test_register_device_with_integer_id(self, service):
        """Should accept integer device IDs for backward compatibility."""
        device_data = DeviceCreate(
            device_id=1,
            name="Device One",
            device_type="server",
            ip_address="10.0.0.1",
            status="online"
        )

        result = service.register(device_data)

        assert result["device_id"] == 1
        assert result["name"] == "Device One"

    def test_register_duplicate_device_id_raises_409(self, service):
        """Should raise DeviceAlreadyExistsError for duplicate device ID."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        # First registration succeeds
        service.register(device_data)

        # Second registration with same ID fails
        with pytest.raises(DeviceAlreadyExistsError) as exc_info:
            service.register(device_data)

        assert "RTR-101" in str(exc_info.value)

    def test_register_duplicate_ip_address_raises_409(self, service):
        """Should raise DeviceAlreadyExistsError for duplicate IP address."""
        device1 = DeviceCreate(
            device_id="RTR-101",
            name="Router 1",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        device2 = DeviceCreate(
            device_id="RTR-102",
            name="Router 2",
            device_type="router",
            ip_address="192.168.10.1",  # Same IP as device1
            status="online"
        )

        # First device succeeds
        service.register(device1)

        # Second device with same IP fails
        with pytest.raises(DeviceAlreadyExistsError) as exc_info:
            service.register(device2)

        assert "192.168.10.1" in str(exc_info.value) or "already" in str(exc_info.value).lower()


class TestDeviceRetrieval:
    """Test device retrieval logic."""

    def test_get_device_success(self, service):
        """Should retrieve an existing device."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)
        result = service.get("RTR-101")

        assert result["device_id"] == "RTR-101"
        assert result["name"] == "Branch Router"

    def test_get_nonexistent_device_raises_404(self, service):
        """Should raise DeviceNotFoundError for missing device."""
        with pytest.raises(DeviceNotFoundError) as exc_info:
            service.get("NONEXISTENT")

        assert "NONEXISTENT" in str(exc_info.value)

    def test_list_devices_empty(self, service):
        """Should return empty list when no devices registered."""
        result = service.list()

        assert result == []

    def test_list_devices_multiple(self, service):
        """Should return all registered devices."""
        device1 = DeviceCreate(
            device_id="RTR-101",
            name="Router 1",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        device2 = DeviceCreate(
            device_id="RTR-102",
            name="Router 2",
            device_type="router",
            ip_address="192.168.10.2",
            status="online"
        )

        service.register(device1)
        service.register(device2)

        result = service.list()

        assert len(result) == 2
        assert any(d["device_id"] == "RTR-101" for d in result)
        assert any(d["device_id"] == "RTR-102" for d in result)


class TestStatusUpdate:
    """Test device status update logic."""

    def test_update_status_success(self, service):
        """Should update device status successfully."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        status_update = StatusUpdate(status="offline")
        result = service.update_status("RTR-101", status_update)

        assert result["status"] == "offline"

    def test_update_nonexistent_device_raises_404(self, service):
        """Should raise DeviceNotFoundError for missing device."""
        status_update = StatusUpdate(status="offline")

        with pytest.raises(DeviceNotFoundError):
            service.update_status("NONEXISTENT", status_update)


class TestOfflineAlerts:
    """Test offline alert trigger logic."""

    def test_initial_offline_registration_no_alert(self, service, repository):
        """Should NOT create alert when device registered as offline."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="offline"  # Registered as offline
        )

        service.register(device_data)
        alerts = repository.list_alerts()

        assert len(alerts) == 0, "No alert should be created for initial offline registration"

    def test_online_to_offline_creates_alert(self, service, repository):
        """Should create alert on online → offline transition."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"  # Registered as online
        )

        service.register(device_data)

        # Transition to offline
        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)

        alerts = repository.list_alerts()

        assert len(alerts) == 1, "One alert should be created for online→offline transition"
        assert alerts[0]["device_id"] == "RTR-101"
        assert "offline" in alerts[0]["message"].lower()

    def test_offline_to_offline_no_new_alert(self, service, repository):
        """Should NOT create new alert when already offline and status set to offline again."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        # First transition to offline (creates alert)
        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)

        alerts_after_first = repository.list_alerts()
        assert len(alerts_after_first) == 1

        # Second transition to offline (should not create new alert)
        service.update_status("RTR-101", status_update)

        alerts_after_second = repository.list_alerts()
        assert len(alerts_after_second) == 1, "Alert count should remain 1"

    def test_offline_to_online_no_alert(self, service, repository):
        """Should NOT create alert for offline → online transition."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="offline"  # Start as offline
        )

        service.register(device_data)

        # Transition to online
        status_update = StatusUpdate(status="online")
        service.update_status("RTR-101", status_update)

        alerts = repository.list_alerts()

        assert len(alerts) == 0, "No alert should be created for offline→online transition"

    def test_online_offline_online_sequence(self, service, repository):
        """Test full sequence: online → offline (alert) → online (no alert)."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        # Transition to offline (should create alert)
        status_update_offline = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update_offline)

        alerts_after_offline = repository.list_alerts()
        assert len(alerts_after_offline) == 1

        # Transition back to online (should not create alert)
        status_update_online = StatusUpdate(status="online")
        service.update_status("RTR-101", status_update_online)

        alerts_after_online = repository.list_alerts()
        assert len(alerts_after_online) == 1, "Alert count should remain 1"


class TestAlertContent:
    """Test alert message content."""

    def test_alert_contains_device_name(self, service, repository):
        """Alert message should include device name."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)

        alerts = repository.list_alerts()
        assert "Branch Router" in alerts[0]["message"]

    def test_alert_contains_ip_address(self, service, repository):
        """Alert message should include IP address."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)

        alerts = repository.list_alerts()
        assert "192.168.10.1" in alerts[0]["message"]

    def test_alert_has_timestamp(self, service, repository):
        """Alert should have a timestamp."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)

        alerts = repository.list_alerts()
        assert alerts[0]["timestamp"] is not None
        assert isinstance(alerts[0]["timestamp"], datetime)


class TestDataIsolation:
    """Test that repository returns isolated copies of data."""

    def test_returned_device_is_copy(self, service, repository):
        """Modifying returned device should not affect stored data."""
        device_data = DeviceCreate(
            device_id="RTR-101",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        service.register(device_data)

        # Get device and try to modify it
        device = service.get("RTR-101")
        device["name"] = "Modified Name"

        # Original should be unchanged
        original = service.get("RTR-101")
        assert original["name"] == "Branch Router"

    def test_returned_list_is_copy(self, service, repository):
        """Modifying returned list should not affect stored data."""
        device1 = DeviceCreate(
            device_id="RTR-101",
            name="Router 1",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        device2 = DeviceCreate(
            device_id="RTR-102",
            name="Router 2",
            device_type="router",
            ip_address="192.168.10.2",
            status="online"
        )

        service.register(device1)
        service.register(device2)

        # Get list and modify it
        devices = service.list()
        devices.clear()

        # Original list should be unchanged
        devices_again = service.list()
        assert len(devices_again) == 2


class TestMultipleDevices:
    """Test handling multiple devices."""

    def test_separate_devices_no_cross_contamination(self, service, repository):
        """Status change on one device should not affect another."""
        device1 = DeviceCreate(
            device_id="RTR-101",
            name="Router 1",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        device2 = DeviceCreate(
            device_id="RTR-102",
            name="Router 2",
            device_type="router",
            ip_address="192.168.10.2",
            status="online"
        )

        service.register(device1)
        service.register(device2)

        # Change device1 to offline
        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)

        # Device2 should still be online
        device2_result = service.get("RTR-102")
        assert device2_result["status"] == "online"

    def test_multiple_offline_alerts(self, service, repository):
        """Multiple devices going offline should create multiple alerts."""
        device1 = DeviceCreate(
            device_id="RTR-101",
            name="Router 1",
            device_type="router",
            ip_address="192.168.10.1",
            status="online"
        )

        device2 = DeviceCreate(
            device_id="RTR-102",
            name="Router 2",
            device_type="router",
            ip_address="192.168.10.2",
            status="online"
        )

        service.register(device1)
        service.register(device2)

        # Both go offline
        status_update = StatusUpdate(status="offline")
        service.update_status("RTR-101", status_update)
        service.update_status("RTR-102", status_update)

        alerts = repository.list_alerts()
        assert len(alerts) == 2
        alert_ids = {alert["device_id"] for alert in alerts}
        assert alert_ids == {"RTR-101", "RTR-102"}
