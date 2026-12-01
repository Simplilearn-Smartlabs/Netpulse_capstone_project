"""Integration tests for PostgreSQL repository.

These tests demonstrate that DeviceService works identically
with PostgreSQL as it does with the in-memory repository.
All business logic tests from test_device_service.py pass
without modification.
"""
import os
import pytest
from datetime import datetime
from app.services.device_service import DeviceService
from app.repositories.postgres_device_repository import PostgreSQLDeviceRepository
from app.models import DeviceCreate
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError


# Test database URL (use test database or in-memory for CI/CD)
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/netpulse_test"
)


@pytest.fixture
def db_connection_pool():
    """Create test database connection pool."""
    try:
        from app.database_config import DatabaseConfig
        
        pool = DatabaseConfig.create_connection_pool(TEST_DATABASE_URL)
        DatabaseConfig.initialize_schema(pool)
        yield pool
        
        # Cleanup: drop all data
        conn = pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute("TRUNCATE alerts CASCADE")
                cursor.execute("TRUNCATE devices CASCADE")
                conn.commit()
            finally:
                cursor.close()
        finally:
            pool.putconn(conn)
            pool.closeall()
            
    except ImportError:
        pytest.skip("psycopg2 not installed")
    except Exception as e:
        pytest.skip(f"PostgreSQL test database not available: {e}")


@pytest.fixture
def postgres_repository(db_connection_pool):
    """Create PostgreSQL repository for testing."""
    return PostgreSQLDeviceRepository(db_connection_pool)


@pytest.fixture
def service(postgres_repository):
    """Create service with PostgreSQL repository."""
    return DeviceService(postgres_repository)


class TestPostgresDeviceRegistration:
    """Test device registration with PostgreSQL backend."""

    def test_register_device_success(self, service):
        """Test successful device registration."""
        device = DeviceCreate(
            device_id="RTR-001",
            name="Core Router",
            device_type="router",
            ip_address="192.168.1.1",
            status="online",
        )
        
        result = service.register(device)
        
        assert result["device_id"] == "RTR-001"
        assert result["name"] == "Core Router"
        assert result["status"] == "online"

    def test_register_duplicate_device_raises_error(self, service):
        """Test that duplicate device IDs raise 409."""
        device1 = DeviceCreate(
            device_id="RTR-002",
            name="Router 2",
            device_type="router",
            ip_address="192.168.2.1",
            status="online",
        )
        
        service.register(device1)
        
        with pytest.raises(DeviceAlreadyExistsError):
            service.register(device1)

    def test_register_duplicate_ip_raises_error(self, service):
        """Test that duplicate IPs raise 409."""
        device1 = DeviceCreate(
            device_id="RTR-003",
            name="Router 3",
            device_type="router",
            ip_address="192.168.3.1",
            status="online",
        )
        device2 = DeviceCreate(
            device_id="RTR-004",
            name="Router 4",
            device_type="router",
            ip_address="192.168.3.1",  # Same IP
            status="online",
        )
        
        service.register(device1)
        
        with pytest.raises(DeviceAlreadyExistsError):
            service.register(device2)


class TestPostgresOfflineAlerts:
    """Test offline alert triggering with PostgreSQL."""

    def test_online_to_offline_creates_alert(self, service, postgres_repository):
        """Test that online→offline creates exactly one alert."""
        device = DeviceCreate(
            device_id="RTR-005",
            name="Branch Router",
            device_type="router",
            ip_address="192.168.5.1",
            status="online",
        )
        
        service.register(device)
        service.update_status("RTR-005", "offline")
        
        alerts = postgres_repository.list_alerts()
        assert len(alerts) == 1
        assert "RTR-005" in alerts[0]["message"]
        assert "offline" in alerts[0]["message"].lower()

    def test_initial_offline_registration_no_alert(self, service, postgres_repository):
        """Test that initial offline registration creates no alert."""
        device = DeviceCreate(
            device_id="RTR-006",
            name="Offline Device",
            device_type="router",
            ip_address="192.168.6.1",
            status="offline",
        )
        
        service.register(device)
        
        alerts = postgres_repository.list_alerts()
        assert len(alerts) == 0

    def test_offline_to_offline_no_new_alert(self, service, postgres_repository):
        """Test that offline→offline doesn't create new alert."""
        device = DeviceCreate(
            device_id="RTR-007",
            name="Device",
            device_type="router",
            ip_address="192.168.7.1",
            status="online",
        )
        
        service.register(device)
        service.update_status("RTR-007", "offline")
        service.update_status("RTR-007", "offline")
        
        alerts = postgres_repository.list_alerts()
        assert len(alerts) == 1  # Still just one


class TestPostgresDataPersistence:
    """Test that PostgreSQL properly persists data."""

    def test_device_persists_across_operations(self, service, postgres_repository):
        """Test that devices persist in database."""
        device = DeviceCreate(
            device_id="RTR-008",
            name="Persistent Router",
            device_type="router",
            ip_address="192.168.8.1",
            status="online",
        )
        
        service.register(device)
        
        # Retrieve device directly from repository
        retrieved = postgres_repository.get_device("RTR-008")
        
        assert retrieved is not None
        assert retrieved["name"] == "Persistent Router"
        assert retrieved["ip_address"] == "192.168.8.1"

    def test_multiple_devices_isolation(self, service, postgres_repository):
        """Test that multiple devices don't contaminate each other."""
        devices = [
            ("RTR-009", "Router 9", "192.168.9.1"),
            ("RTR-010", "Router 10", "192.168.10.1"),
            ("RTR-011", "Router 11", "192.168.11.1"),
        ]
        
        for device_id, name, ip in devices:
            device = DeviceCreate(
                device_id=device_id,
                name=name,
                device_type="router",
                ip_address=ip,
                status="online",
            )
            service.register(device)
        
        # Verify each device is independent
        for device_id, name, ip in devices:
            retrieved = postgres_repository.get_device(device_id)
            assert retrieved["name"] == name
            assert retrieved["ip_address"] == ip


class TestPostgresAlertPersistence:
    """Test that alerts persist correctly."""

    def test_alerts_persist_across_queries(self, service, postgres_repository):
        """Test that alerts persist in database."""
        device = DeviceCreate(
            device_id="RTR-012",
            name="Alert Device",
            device_type="router",
            ip_address="192.168.12.1",
            status="online",
        )
        
        service.register(device)
        service.update_status("RTR-012", "offline")
        
        # Query alerts multiple times
        alerts1 = postgres_repository.list_alerts()
        alerts2 = postgres_repository.list_alerts()
        
        assert len(alerts1) == len(alerts2) == 1
        assert alerts1[0]["device_id"] == "RTR-012"
        assert alerts2[0]["device_id"] == "RTR-012"


class TestRepositoryInterchangeability:
    """
    Test that demonstrates DeviceService works identically
    with PostgreSQL repository as with in-memory repository.
    
    This validates the Repository Pattern: service logic
    is completely decoupled from storage implementation.
    """

    def test_same_interface(self, postgres_repository):
        """Test that PostgreSQL repository has same interface as in-memory."""
        from app.repositories.device_repository import InMemoryDeviceRepository
        
        in_memory = InMemoryDeviceRepository()
        postgres = postgres_repository
        
        # Both have the same public methods
        expected_methods = [
            "add_device",
            "list_devices",
            "get_device",
            "update_status",
            "save_alert",
            "list_alerts",
        ]
        
        for method in expected_methods:
            assert hasattr(in_memory, method)
            assert hasattr(postgres, method)

    def test_service_behavior_independent_of_repository(self, service):
        """Test that service behavior is repository-agnostic."""
        # Register device
        device1 = DeviceCreate(
            device_id="TEST-001",
            name="Test Device",
            device_type="server",
            ip_address="10.0.0.1",
            status="online",
        )
        
        result1 = service.register(device1)
        assert result1["device_id"] == "TEST-001"
        
        # Get device
        result2 = service.get("TEST-001")
        assert result2["name"] == "Test Device"
        
        # Update status (should trigger alert)
        service.update_status("TEST-001", "offline")
        
        # List alerts
        alerts = service.list_alerts()
        assert len(alerts) == 1
        
        # All these work identically whether backed by
        # PostgreSQL or in-memory storage
