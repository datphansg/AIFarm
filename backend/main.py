"""
Farm AI Backend - Main Application Entry Point
FastAPI application for farm management and monitoring
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from logger import logger
from routes.farm_routes import router as farm_router
from routes.sensor_routes import router as sensor_router
from config import get_settings
from database import engine, Base
from models.farm import Farm  # Import models to register them
from models.sensor import SensorLog

# Initialize application
settings = get_settings()

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created successfully")
app = FastAPI(
    title="Farm AI API",
    description="AI-powered farm management system API",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers with prefix
app.include_router(farm_router, prefix="/api/v1/farms", tags=["farms"])
app.include_router(sensor_router, prefix="/api/v1/sensors", tags=["sensors"])

# Root endpoint
@app.get("/", tags=["health"])
def root():
    """Health check and welcome endpoint"""
    return {
        "message": "Farm AI Agent Running",
        "version": "1.0.0",
        "status": "healthy"
    }

# Health check endpoint
@app.get("/health", tags=["health"])
def health_check():
    """Detailed health check endpoint"""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "debug": settings.debug
    }

# Startup event
@app.on_event("startup")
async def startup_event():
    """Log startup event"""
    logger.info("Farm AI Backend startup")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug mode: {settings.debug}")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown event"""
    logger.info("Farm AI Backend shutdown")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
