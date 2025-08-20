"""
Main API Router for Soul Sync

Includes all feature-specific routers and provides the main API endpoint structure.
"""

from fastapi import APIRouter

from app.api.v1.endpoints import health, users, ai_interactions, streaming, divination

# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(ai_interactions.router, prefix="/ai", tags=["ai-interactions"])
api_router.include_router(streaming.router, prefix="/streaming", tags=["streaming"])
api_router.include_router(divination.router, prefix="/divination", tags=["divination"])

# Add API info endpoint
@api_router.get("/")
async def api_info():
    """API information and available endpoints"""
    return {
        "api": "Soul Sync API v1",
        "version": "1.0.0",
        "description": "AI-Powered Spiritual Wellness Platform API",
        "endpoints": {
            "health": "/health",
            "users": "/users",
            "ai_interactions": "/ai",
            "streaming": "/streaming",
            "divination": "/divination"
        },
        "documentation": "/docs"
    }
