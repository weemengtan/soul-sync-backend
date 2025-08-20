"""
Main FastAPI Application for Soul Sync

Creates and configures the FastAPI app with all middleware, routes, and startup/shutdown events.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core import (
    settings, init_db, close_db, close_redis,
    check_db_health, check_cache_health
)
from app.core.exceptions import SoulSyncException
from app.core.logging import setup_logging, get_logger, log_startup_info, log_database_status, log_shutdown_info, log_health_check
from app.api.v1.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger = get_logger("lifespan")
    
    # Startup
    log_startup_info(logger)
    
    # Initialize database
    try:
        await init_db()
        log_database_status(logger, success=True)
    except Exception as e:
        log_database_status(logger, success=False, error=str(e))
        raise
    
    yield
    
    # Shutdown
    log_shutdown_info(logger)
    
    # Close connections
    await close_db()
    await close_redis()


def create_application() -> FastAPI:
    """Create and configure FastAPI application"""
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="AI-Powered Spiritual Wellness Platform Backend",
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        openapi_url="/openapi.json" if settings.DEBUG else None,
        lifespan=lifespan,
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS or ["http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
        allow_headers=["*"],
        expose_headers=["*"],
    )
    
    # Add trusted host middleware (for production)
    if settings.ENVIRONMENT == "production":
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=["*"]  # Configure with actual domains in production
        )
    
    # Add CORS preflight handler
    @app.options("/{full_path:path}")
    async def options_handler(request: Request):
        """Handle CORS preflight requests"""
        origin = request.headers.get("origin", "http://localhost:3000")
        if settings.ALLOWED_ORIGINS and origin not in settings.ALLOWED_ORIGINS:
            origin = settings.ALLOWED_ORIGINS[0] if settings.ALLOWED_ORIGINS else "http://localhost:3000"
        
        return JSONResponse(
            content={},
            headers={
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS, PATCH",
                "Access-Control-Allow-Headers": "*",
                "Access-Control-Allow-Credentials": "true",
            }
        )

    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    # Add health check endpoint
    @app.get("/health")
    async def health_check():
        """Overall health check endpoint"""
        logger = get_logger("health_check")
        
        db_healthy = await check_db_health()
        cache_healthy = await check_cache_health()
        
        overall_healthy = db_healthy and cache_healthy
        
        # Log health check results for production monitoring
        log_health_check(logger, "database", db_healthy)
        log_health_check(logger, "cache", cache_healthy)
        
        return {
            "status": "healthy" if overall_healthy else "unhealthy",
            "timestamp": "2024-12-19T00:00:00Z",
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
            "services": {
                "database": "healthy" if db_healthy else "unhealthy",
                "cache": "healthy" if cache_healthy else "unhealthy",
            }
        }
    
    # Add root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with application info"""
        return {
            "message": "Welcome to Soul Sync Backend",
            "version": settings.APP_VERSION,
            "status": "running",
            "docs": "/docs" if settings.DEBUG else "Documentation disabled in production"
        }
    
    # Global exception handlers
    @app.exception_handler(SoulSyncException)
    async def soul_sync_exception_handler(request: Request, exc: SoulSyncException):
        """Handle Soul Sync custom exceptions"""
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.error_code or "SOUL_SYNC_ERROR",
                "message": exc.message,
                "details": exc.details,
                "timestamp": "2024-12-19T00:00:00Z"  # TODO: Use actual timestamp
            }
        )
    
    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        """Handle HTTP exceptions"""
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "HTTP_ERROR",
                "message": exc.detail,
                "status_code": exc.status_code,
                "timestamp": "2024-12-19T00:00:00Z"  # TODO: Use actual timestamp
            }
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """Handle request validation errors"""
        return JSONResponse(
            status_code=422,
            content={
                "error": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": exc.errors(),
                "timestamp": "2024-12-19T00:00:00Z"  # TODO: Use actual timestamp
            }
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """Handle general exceptions"""
        return JSONResponse(
            status_code=500,
            content={
                "error": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
                "details": str(exc) if settings.DEBUG else "Internal server error",
                "timestamp": "2024-12-19T00:00:00Z"  # TODO: Use actual timestamp
            }
        )
    
    return app


# Create the application instance
app = create_application()


if __name__ == "__main__":
    import uvicorn
    
    # Setup logging
    setup_logging()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
