"""Main application entry point with configurable repository."""
import os
from fastapi import FastAPI
from app.routes.devices import router
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService

app = FastAPI(
    title="Netpulse Device Management",
    description="Device management API with event-driven alerts",
    version="1.0.0",
)

# Global repository instance (can be in-memory or PostgreSQL)
_repository = None


def get_repository():
    """Get the configured repository instance.
    
    Returns in-memory repository for development/testing,
    or PostgreSQL repository if DATABASE_URL is set.
    """
    global _repository
    
    if _repository is None:
        env = os.getenv("ENVIRONMENT", "development")
        db_url = os.getenv("DATABASE_URL")
        
        if env == "production" and db_url:
            # PostgreSQL in production
            from app.database_config import DatabaseConfig
            from app.repositories.postgres_device_repository import PostgreSQLDeviceRepository
            
            pool = DatabaseConfig.create_connection_pool(db_url)
            DatabaseConfig.initialize_schema(pool)
            _repository = PostgreSQLDeviceRepository(pool)
        else:
            # In-memory for development/testing
            _repository = InMemoryDeviceRepository()
    
    return _repository


@app.on_event("startup")
async def startup_event():
    """Initialize repository on app startup."""
    get_repository()


# Include router with shared repository
app.include_router(router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
