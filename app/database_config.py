"""Database configuration and connection pool management."""
import os
from typing import Optional


class DatabaseConfig:
    """Database configuration from environment variables."""

    @staticmethod
    def get_database_url() -> str:
        """Get PostgreSQL connection string from environment.
        
        Returns:
            PostgreSQL connection URL
            
        Raises:
            ValueError: If DATABASE_URL not set
        """
        db_url = os.getenv("DATABASE_URL")
        if not db_url:
            raise ValueError(
                "DATABASE_URL environment variable not set. "
                "Set it to: postgresql://user:password@localhost/netpulse"
            )
        return db_url

    @staticmethod
    def create_connection_pool(database_url: str, min_conn: int = 1, max_conn: int = 10):
        """Create a psycopg2 connection pool.
        
        Args:
            database_url: PostgreSQL connection URL
            min_conn: Minimum connections in pool
            max_conn: Maximum connections in pool
            
        Returns:
            psycopg2 SimpleConnectionPool
            
        Raises:
            ImportError: If psycopg2 not installed
            psycopg2.Error: If connection fails
        """
        try:
            import psycopg2.pool
        except ImportError:
            raise ImportError(
                "psycopg2 required for PostgreSQL support. "
                "Install with: pip install psycopg2-binary"
            )

        try:
            pool = psycopg2.pool.SimpleConnectionPool(
                min_conn, max_conn, database_url
            )
            return pool
        except Exception as e:
            raise RuntimeError(f"Failed to connect to database: {e}")

    @staticmethod
    def initialize_schema(connection_pool) -> None:
        """Create database schema if it doesn't exist.
        
        Args:
            connection_pool: psycopg2 connection pool
            
        Raises:
            Exception: If schema creation fails
        """
        schema_sql = """
        CREATE TABLE IF NOT EXISTS devices (
            device_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            device_type TEXT NOT NULL CHECK (device_type IN ('router', 'switch', 'server')),
            ip_address TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'online' CHECK (status IN ('online', 'offline')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS alerts (
            alert_id UUID PRIMARY KEY,
            device_id TEXT NOT NULL REFERENCES devices(device_id) ON DELETE CASCADE,
            message TEXT NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_alerts_device_id ON alerts(device_id);
        CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp DESC);
        CREATE INDEX IF NOT EXISTS idx_devices_status ON devices(status);
        """

        conn = connection_pool.getconn()
        try:
            cursor = conn.cursor()
            try:
                cursor.execute(schema_sql)
                conn.commit()
            finally:
                cursor.close()
        finally:
            connection_pool.putconn(conn)
