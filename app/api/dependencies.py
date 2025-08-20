"""
Centralized API Dependencies for Soul Sync

Provides reusable dependencies for authentication, database access, and other common
API requirements. This follows DRY principles and ensures consistency across endpoints.
"""

from typing import Annotated, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.services.auth import auth_service
from app.models.user import User

# Security scheme for JWT tokens
security = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)],
    db: Annotated[AsyncSession, Depends(get_async_db)]
) -> User:
    """
    Get current authenticated user from JWT token
    
    This is a reusable dependency that can be used across all protected endpoints.
    It validates the JWT token and returns the authenticated user.
    
    Args:
        credentials: HTTP Bearer token from request header
        db: Database session dependency
        
    Returns:
        User: Authenticated user object
        
    Raises:
        HTTPException: If token is invalid, expired, or user not found
    """
    try:
        return await auth_service.get_current_user(credentials.credentials, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )


# Type alias for easier use in endpoint functions
CurrentUser = Annotated[User, Depends(get_current_user)]
DatabaseSession = Annotated[AsyncSession, Depends(get_async_db)]


# Optional authentication dependency for endpoints that can work with or without auth
async def get_optional_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)] = None,
    db: Annotated[AsyncSession, Depends(get_async_db)] = None
) -> User | None:
    """
    Get current authenticated user if token is provided, otherwise return None
    
    This is useful for endpoints that can work with or without authentication,
    such as public features that can be enhanced with user context.
    
    Args:
        credentials: Optional HTTP Bearer token from request header
        db: Database session dependency
        
    Returns:
        User | None: Authenticated user object or None if no token provided
    """
    if not credentials:
        return None
    
    try:
        return await auth_service.get_current_user(credentials.credentials, db)
    except (HTTPException, Exception):
        # If authentication fails, return None instead of raising an error
        return None


# Type alias for optional authentication
OptionalCurrentUser = Annotated[User | None, Depends(get_optional_current_user)]


async def get_user_profile_for_cache(user_id: int, db: AsyncSession) -> Dict[str, Any]:
    """Get user profile data for cache operations"""
    try:
        # Get user with profile information
        user = await db.get(User, user_id)
        if not user:
            return {}
        
        # Extract relevant profile data for cache
        profile_data = {
            "id": user.id,
            "dominantElement": getattr(user.profile, 'dominantElement', None) if user.profile else None,
            "spiritAnimal": getattr(user.profile, 'spiritAnimal', None) if user.profile else None,
            "auraColor": getattr(user.profile, 'auraColor', None) if user.profile else None,
            "spiritualJourneyStage": getattr(user.profile, 'spiritualJourneyStage', None) if user.profile else None,
            "preferredMeditationStyle": getattr(user.profile, 'preferredMeditationStyle', None) if user.profile else None,
            "timeOfDay": getattr(user.profile, 'timeOfDay', None) if user.profile else None,
            "lifeCircumstances": getattr(user.profile, 'lifeCircumstances', None) if user.profile else None
        }
        
        # Filter out None values
        return {k: v for k, v in profile_data.items() if v is not None}
    except Exception:
        return {}
