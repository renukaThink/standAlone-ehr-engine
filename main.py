"""
FastAPI application entry point for EHR Server.
"""
import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from config.database import connect_to_mongo, close_mongo_connection
from config.settings import settings
from routes import connections, patients, appointments
from utils.exceptions import EHRException

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format=settings.LOG_FORMAT,
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Set specific loggers to appropriate levels
logging.getLogger("uvicorn").setLevel(logging.INFO)
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    # Startup
    logger.info("Starting EHR Server...")
    try:
        await connect_to_mongo()
        logger.info("EHR Server started successfully")
    except Exception as e:
        logger.error(f"Failed to start EHR Server: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down EHR Server...")
    await close_mongo_connection()
    logger.info("EHR Server shut down")


# Create FastAPI app
app = FastAPI(
    title="EHR Integration Server",
    description="Unified API for integrating with multiple EHR systems (ElationHealth, AthenaHealth, NextTech)",
    version="1.0.0",
    lifespan=lifespan,
    root_path=""
)

# CORS middleware
default_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

allowed_origins = default_origins.copy()
if settings.CORS_ORIGINS:
    production_origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]
    allowed_origins.extend(production_origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)


# Exception handlers
@app.exception_handler(EHRException)
async def ehr_exception_handler(request, exc: EHRException):
    """Handle EHR-specific exceptions."""
    return JSONResponse(
        status_code=400,
        content={"error": exc.__class__.__name__, "message": str(exc)}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "InternalServerError", "message": "An internal server error occurred"}
    )


# Include routers
app.include_router(connections.router)
app.include_router(patients.router)
app.include_router(appointments.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "EHR Integration Server",
        "version": "1.0.0",
        "status": "running",
        "supported_providers": ["elation", "athena", "nexttech"]
    }


@app.get("/health")
@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    from config.database import get_database
    
    db_status = "connected"
    try:
        db = get_database()
        if not db:
            db_status = "disconnected"
        else:
            await db.client.admin.command('ping')
    except Exception:
        db_status = "disconnected"
    
    return {
        "status": "healthy" if db_status == "connected" else "degraded",
        "environment": settings.ENV,
        "database": db_status
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        proxy_headers=True,
        forwarded_allow_ips="*"
    )

