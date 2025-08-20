"""
Streaming API endpoints for Soul Sync

Handles Server-Sent Events (SSE) for real-time AI response streaming.
Enhanced with intelligent caching for improved performance.
"""

import json
import asyncio
from typing import AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException, Request
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel

from app.services.llm import LLMService
from app.services.personalization import PersonalizationService
from app.core.cache import llm_cache
from app.core.database import get_async_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_user, get_user_profile_for_cache
from app.core.logging import get_logger
from app.models.user import User

# Create logger instance for this module
logger = get_logger("streaming")

router = APIRouter()


class AIRequest(BaseModel):
    """Request model for AI interactions"""
    question: str
    feature_type: str
    user_profile: dict


class CacheStatsRequest(BaseModel):
    """Request model for cache statistics"""
    feature_type: str
    user_profile: dict


@router.post("/ai-response")
async def stream_ai_response(
    request: AIRequest,
    db: AsyncSession = Depends(get_async_db)
):
    """
    Stream AI response using Server-Sent Events (SSE) with intelligent caching
    """
    try:
        # Validate feature type
        if request.feature_type not in ["meditation", "journal", "divination", "wisdom", "companion", "assessment"]:
            raise HTTPException(status_code=400, detail="Invalid feature type")
        
        # Create personalized prompt
        personalization_service = PersonalizationService()
        prompt = await personalization_service.create_prompt(
            question=request.question,
            feature_type=request.feature_type,
            user_profile=request.user_profile
        )
        
        # Get LLM service and stream response
        llm_service = LLMService()
        
        try:
            return EventSourceResponse(
                generate_stream(
                    llm_service=llm_service,
                    prompt=prompt,
                    feature_type=request.feature_type,
                    user_profile=request.user_profile
                ),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Allow-Headers": "*",
                }
            )
        finally:
            # Ensure LLM service is properly closed
            await llm_service.close()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Streaming error: {str(e)}")


@router.get("/cache-stats/{feature_type}")
async def get_cache_stats(
    feature_type: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db)
):
    """Get cache statistics for a user and feature type"""
    try:
        # Get user profile for cache analysis
        user_profile = await get_user_profile_for_cache(current_user.id, db)
        
        # Get cache statistics
        stats = await llm_cache.get_cache_stats(user_profile, feature_type)
        
        # Get token savings estimate
        token_savings = await llm_cache.get_token_savings_estimate(user_profile, feature_type)
        
        return {
            "success": True,
            "feature_type": feature_type,
            "cache_stats": stats,
            "token_savings": token_savings,
            "user_id": current_user.id
        }
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to get cache statistics")

@router.post("/cache/invalidate/{feature_type}")
async def invalidate_feature_cache(
    feature_type: str,
    current_user: User = Depends(get_current_user)
):
    """Invalidate all cache for a specific feature type"""
    try:
        success = await llm_cache.invalidate_feature_cache(feature_type)
        
        if success:
            return {
                "success": True,
                "message": f"Cache invalidated for {feature_type}",
                "feature_type": feature_type
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to invalidate cache")
    except Exception as e:
        logger.error(f"Error invalidating feature cache: {e}")
        raise HTTPException(status_code=500, detail="Failed to invalidate cache")

@router.post("/cache/invalidate/user")
async def invalidate_user_cache(
    current_user: User = Depends(get_current_user)
):
    """Invalidate all cache for the current user"""
    try:
        success = await llm_cache.invalidate_user_cache(str(current_user.id))
        
        if success:
            return {
                "success": True,
                "message": "User cache invalidated",
                "user_id": current_user.id
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to invalidate user cache")
    except Exception as e:
        logger.error(f"Error invalidating user cache: {e}")
        raise HTTPException(status_code=500, detail="Failed to invalidate user cache")

@router.get("/cache/optimization-recommendations")
async def get_cache_optimization_recommendations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db)
):
    """Get cache optimization recommendations for the current user"""
    try:
        # Get user profile for cache analysis
        user_profile = await get_user_profile_for_cache(current_user.id, db)
        
        # Get recommendations for all features
        features = ["meditation", "divination", "companion", "journal", "wisdom"]
        recommendations = {}
        
        for feature in features:
            token_savings = await llm_cache.get_token_savings_estimate(user_profile, feature)
            recommendations[feature] = {
                "efficiency": token_savings["cache_efficiency"],
                "savings_percent": token_savings["average_savings_percent"],
                "recommendations": token_savings["recommendations"]
            }
        
        return {
            "success": True,
            "user_id": current_user.id,
            "feature_recommendations": recommendations,
            "overall_efficiency": "high" if all(r["efficiency"] == "high" for r in recommendations.values()) else "medium"
        }
    except Exception as e:
        logger.error(f"Error getting optimization recommendations: {e}")
        raise HTTPException(status_code=500, detail="Failed to get optimization recommendations")


async def generate_stream(
    llm_service: LLMService,
    prompt: str,
    feature_type: str,
    user_profile: dict
) -> AsyncGenerator[dict, None]:
    """
    Generate streaming response from LLM service with caching support
    """
    try:
        async for chunk in llm_service.stream_response(
            prompt=prompt,
            feature_type=feature_type,
            user_profile=user_profile
        ):
            # Skip empty content chunks (completion signals)
            if chunk.get("content", "").strip() or chunk.get("is_complete", False):
                # Format chunk for SSE - this is what was working before
                yield {
                    "event": "ai_response",
                    "data": json.dumps({
                        "content": chunk.get("content", ""),
                        "is_complete": chunk.get("is_complete", False),
                        "cached": chunk.get("cached", False),
                        "similar_cached": chunk.get("similar_cached", False),
                        "personalization_factors": chunk.get("personalization_factors", {}),
                        "llm_metadata": chunk.get("llm_metadata", {}),
                        "feature_type": feature_type
                    })
                }
                
                # Add small delay for natural word-by-word effect
                await asyncio.sleep(0.05)
        
        # Send completion event
        yield {
            "event": "ai_response",
            "data": json.dumps({
                "content": "",
                "is_complete": True,
                "cached": False,
                "similar_cached": False,
                "personalization_factors": {},
                "llm_metadata": {},
                "feature_type": feature_type
            })
        }
        
    except Exception as e:
        # Send error event
        yield {
            "event": "ai_response",
            "data": json.dumps({
                "content": f"Error: {str(e)}",
                "is_complete": True,
                "cached": False,
                "similar_cached": False,
                "personalization_factors": {},
                "llm_metadata": {"error": str(e)},
                "feature_type": feature_type
            })
        }
