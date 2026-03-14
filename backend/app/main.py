"""
GuideWell AI - FastAPI Main Application
Entry point for the backend API server
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.routes import groundwater, chat
from app.models.schemas import HealthCheck

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.debug else logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Pre-initialize services
    from app.services.groundwater_service import get_groundwater_service
    from app.services.chat_service import get_chat_service
    
    try:
        gw_service = get_groundwater_service()
        districts = gw_service.get_districts()
        logger.info(f"Loaded groundwater data for {len(districts)} districts")
    except Exception as e:
        logger.error(f"Error initializing groundwater service: {e}")
    
    try:
        chat_service = get_chat_service()
        logger.info(f"Chat service initialized (RAG: {chat_service._initialized})")
    except Exception as e:
        logger.error(f"Error initializing chat service: {e}")
    
    logger.info("✅ GuideWell AI is ready!")
    
    yield
    
    # Shutdown
    logger.info("Shutting down GuideWell AI...")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(groundwater.router, prefix="/api")
app.include_router(chat.router, prefix="/api")


@app.get("/", response_class=JSONResponse)
async def root():
    """Root endpoint - API information"""
    return {
        "name": settings.app_name,
        "tagline": settings.app_description,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        version=settings.app_version,
        message=f"{settings.app_name} is running!"
    )


@app.get("/api/status")
async def api_status():
    """Detailed API status"""
    from app.services.groundwater_service import get_groundwater_service
    from app.services.chat_service import get_chat_service
    
    gw_service = get_groundwater_service()
    chat_service = get_chat_service()
    
    return {
        "status": "operational",
        "services": {
            "groundwater": {
                "status": "active",
                "districts": len(gw_service.get_districts()),
                "records": len(gw_service.get_all_data())
            },
            "chat": {
                "status": "active",
                "rag_enabled": chat_service._initialized,
                "fallback_enabled": True
            }
        },
        "endpoints": {
            "groundwater": "/api/groundwater",
            "districts": "/api/groundwater/districts",
            "chat": "/api/chat",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
