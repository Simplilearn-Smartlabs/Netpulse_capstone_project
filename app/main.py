from fastapi import FastAPI
from app.routes.devices import router

app = FastAPI(
    title="Netpulse Device Management",
    description="Device management API with event-driven alerts",
    version="1.0.0"
)

# Include router
app.include_router(router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
