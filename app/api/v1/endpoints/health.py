"""
Health Check Endpoints for Soul Sync

Provides detailed health status for individual services and components.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import get_async_db, check_db_health, check_cache_health
from app.core.constants import StatusMessages

router = APIRouter()


@router.get("/db")
async def database_health(db: AsyncSession = Depends(get_async_db)):
    """Database health check"""
    try:
        # Test database connection
        await db.execute("SELECT 1")
        
        return {
            "service": "database",
            "status": "healthy",
            "message": StatusMessages.SUCCESS,
            "details": {
                "type": "postgresql",
                "connection": "active"
            }
        }
    except Exception as e:
        return {
            "service": "database",
            "status": "unhealthy",
            "message": f"Database connection failed: {str(e)}",
            "details": {
                "type": "postgresql",
                "connection": "failed",
                "error": str(e)
            }
        }


@router.get("/cache")
async def cache_health():
    """Redis cache health check"""
    try:
        is_healthy = await check_cache_health()
        
        if is_healthy:
            return {
                "service": "cache",
                "status": "healthy",
                "message": StatusMessages.SUCCESS,
                "details": {
                    "type": "redis",
                    "connection": "active"
                }
            }
        else:
            return {
                "service": "cache",
                "status": "unhealthy",
                "message": "Cache connection failed",
                "details": {
                    "type": "redis",
                    "connection": "failed"
                }
            }
    except Exception as e:
        return {
            "service": "cache",
            "status": "unhealthy",
            "message": f"Cache health check failed: {str(e)}",
            "details": {
                "type": "redis",
                "connection": "failed",
                "error": str(e)
            }
        }


@router.get("/llm")
async def llm_health():
    """LLM service health check"""
    from app.services.llm import LLMService
    
    try:
        llm_service = LLMService()
        health_status = await llm_service.health_check()
        
        return {
            "service": "llm",
            "status": health_status.get("status", "unknown"),
            "message": f"LLM service status: {health_status.get('status', 'unknown')}",
            "details": {
                "provider": health_status.get("provider", "ollama"),
                "model": health_status.get("model", "llama3.2:latest"),
                "connection": health_status.get("status", "unknown"),
                "available": health_status.get("available", False)
            }
        }
    except Exception as e:
        return {
            "service": "llm",
            "status": "unhealthy",
            "message": f"LLM health check failed: {str(e)}",
            "details": {
                "provider": "ollama",
                "connection": "failed",
                "error": str(e)
            }
        }


@router.get("/all")
async def all_health_checks():
    """Comprehensive health check for all services"""
    db_health = await database_health()
    cache_health_result = await cache_health()
    llm_health_result = await llm_health()
    
    # Determine overall status
    all_healthy = all([
        db_health["status"] == "healthy",
        cache_health_result["status"] == "healthy",
        llm_health_result["status"] == "healthy"
    ])
    
    return {
        "overall_status": "healthy" if all_healthy else "unhealthy",
        "timestamp": "2024-12-19T00:00:00Z",  # TODO: Use actual timestamp
        "services": {
            "database": db_health,
            "cache": cache_health_result,
            "llm": llm_health_result
        }
    }
