"""
Freebee FastAPI Application Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import ocr, timetable, events
import os

# Run startup configuration check
if os.getenv("SKIP_STARTUP_CHECK") != "true":
    try:
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from startup_check import check_configuration
        check_configuration()
    except Exception as e:
        print(f"Startup check failed: {e}")

app = FastAPI(
    title="Freebee API",
    description="AI-powered FREE-TIME-FIRST scheduling application - Show your freedom, not your busy schedule",
    version="1.0.0"
)

# Configure CORS for React Native frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Freebee API is running - Your time, your freedom 🐝"}

@app.get("/health")
async def health_check():
    """Health check endpoint with service status"""
    from .services.service_factory import service_factory
    
    return {
        "status": "healthy",
        "service_mode": service_factory.service_mode,
        "architecture": "FREE-TIME-FIRST"
    }

# Include routers
app.include_router(ocr.router)
app.include_router(timetable.router)
app.include_router(events.router)