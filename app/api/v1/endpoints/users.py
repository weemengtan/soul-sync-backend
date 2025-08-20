"""
User Management API endpoints for Soul Sync

Handles user registration, authentication, profile management, and security features.
"""

from datetime import timedelta, datetime
from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr, validator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_async_db
from app.services.auth import auth_service
from app.api.dependencies import CurrentUser, DatabaseSession
from app.models.user import User, UserProfile, SpiritualAssessment, UserAuthToken
from app.core.config import settings

router = APIRouter()
security = HTTPBearer()


# Pydantic models for request/response
class UserRegistrationRequest(BaseModel):
    """User registration request model"""
    email: EmailStr
    username: Optional[str] = None
    first_name: str
    last_name: Optional[str] = None
    phone: Optional[str] = None
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters long')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one number')
        return v


class UserLoginRequest(BaseModel):
    """User login request model"""
    email: EmailStr
    password: str


class UserProfileRequest(BaseModel):
    """User profile update request model"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None


class SpiritualProfileRequest(BaseModel):
    """Spiritual profile creation request model"""
    connection_level: int
    dominant_element: str
    earth_points: int = 0
    water_points: int = 0
    air_points: int = 0
    fire_points: int = 0
    spirit_animal: str
    aura_color: str
    
    @validator('connection_level')
    def validate_connection_level(cls, v):
        if not 1 <= v <= 10:
            raise ValueError('Connection level must be between 1 and 10')
        return v
    
    @validator('dominant_element')
    def validate_dominant_element(cls, v):
        allowed = ['earth', 'water', 'air', 'fire']
        if v not in allowed:
            raise ValueError(f'Dominant element must be one of: {allowed}')
        return v
    
    @validator('spirit_animal')
    def validate_spirit_animal(cls, v):
        allowed = ['wolf', 'owl', 'butterfly', 'turtle', 'dragon', 'eagle']
        if v not in allowed:
            raise ValueError(f'Spirit animal must be one of: {allowed}')
        return v
    
    @validator('aura_color')
    def validate_aura_color(cls, v):
        allowed = ['indigo', 'violet', 'green', 'blue', 'red', 'orange', 'yellow']
        if v not in allowed:
            raise ValueError(f'Aura color must be one of: {allowed}')
        return v


class UserResponse(BaseModel):
    """User response model"""
    id: int
    email: str
    username: Optional[str] = None
    first_name: str
    last_name: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool
    created_at: datetime
    # Temporarily removing updated_at to fix async issue
    
    class Config:
        from_attributes = True
    
    @classmethod
    def from_user(cls, user: "User") -> "UserResponse":
        """Create UserResponse from User model safely"""
        return cls(
            id=user.id,
            email=user.email,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            phone=user.phone,
            is_active=user.is_active,
            created_at=user.created_at
        )


class AuthResponse(BaseModel):
    """Authentication response model"""
    access_token: str
    refresh_token: str
    expires_in: int
    user: UserResponse


class UserProfileResponse(BaseModel):
    """User profile response model"""
    id: int
    user_id: int
    connection_level: int
    dominant_element: str
    earth_points: int
    water_points: int
    air_points: int
    fire_points: int
    spirit_animal: str
    aura_color: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SpiritualAssessmentResponse(BaseModel):
    """Spiritual assessment response model"""
    id: int
    user_id: int
    assessment_date: datetime
    total_score: int
    connection_level: int
    dominant_element: str
    earth_points: int
    water_points: int
    air_points: int
    fire_points: int
    spirit_animal: str
    aura_color: str
    insights: Optional[str] = None
    recommendations: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


# Dependency functions - now using centralized dependencies
async def get_current_user_for_login(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_async_db)
) -> User:
    """Get current authenticated user for login operations"""
    return await auth_service.get_current_user(credentials.credentials, db)


# User registration and authentication endpoints
@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    request: UserRegistrationRequest,
    db: DatabaseSession
):
    """Register a new user"""
    try:
        # Check if user already exists
        result = await db.execute(select(User).where(User.email == request.email))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
        
        if request.username:
            result = await db.execute(select(User).where(User.username == request.username))
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )
        
        # Create new user
        user = User(
            email=request.email,
            username=request.username,
            first_name=request.first_name,
            last_name=request.last_name,
            phone=request.phone,
            password_hash=auth_service.hash_password(request.password)
        )
        
        db.add(user)
        await db.commit()
        await db.refresh(user)
        
        # Create auth tokens
        access_token, refresh_token = await auth_service.create_user_auth_tokens(user, db=db)
        
        # Create response
        user_response = UserResponse.from_user(user)
        auth_response = AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=user_response
        )
        
        return auth_response
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.post("/login", response_model=AuthResponse)
async def login_user(
    request: UserLoginRequest,
    db: DatabaseSession
):
    """Authenticate user and return tokens"""
    try:
        # First check if user exists
        result = await db.execute(select(User).where(User.email == request.email))
        user = result.scalar_one_or_none()
        
        if not user:
            # User doesn't exist - return 404 for new user registration
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account not found. Please create an account first."
            )
        
        # User exists, now authenticate
        authenticated_user = await auth_service.authenticate_user(request.email, request.password, db)
        
        if not authenticated_user:
            # Wrong password for existing user - return 401
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Create auth tokens
        access_token, refresh_token = await auth_service.create_user_auth_tokens(authenticated_user, db=db)
        
        # Create response
        user_response = UserResponse.from_user(authenticated_user)
        auth_response = AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=user_response
        )
        
        return auth_response
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )


@router.post("/refresh", response_model=Dict[str, str])
async def refresh_access_token(
    refresh_token: str,
    db: DatabaseSession
):
    """Refresh access token using refresh token"""
    try:
        new_access_token = await auth_service.refresh_access_token(refresh_token, db)
        return {"access_token": new_access_token}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token refresh failed: {str(e)}"
        )


@router.post("/logout")
async def logout_user(
    refresh_token: str,
    db: DatabaseSession
):
    """Logout user by revoking refresh token"""
    try:
        success = await auth_service.revoke_refresh_token(refresh_token, db)
        if success:
            return {"message": "Successfully logged out"}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid refresh token"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Logout failed: {str(e)}"
        )


# User profile and assessment endpoints
@router.get("/profile", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: CurrentUser,
    db: DatabaseSession
):
    """Get current user's spiritual profile"""
    try:
        result = await db.execute(
            select(UserProfile).where(UserProfile.user_id == current_user.id)
        )
        profile = result.scalar_one_or_none()
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Spiritual profile not found. Please complete your assessment first."
            )
        
        return profile
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get profile: {str(e)}"
        )


@router.post("/profile", response_model=UserProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_user_profile(
    request: SpiritualProfileRequest,
    current_user: CurrentUser,
    db: DatabaseSession
):
    """Create or update user's spiritual profile"""
    try:
        # Check if profile already exists
        result = await db.execute(
            select(UserProfile).where(UserProfile.user_id == current_user.id)
        )
        existing_profile = result.scalar_one_or_none()
        
        if existing_profile:
            # Update existing profile
            existing_profile.connection_level = request.connection_level
            existing_profile.dominant_element = request.dominant_element
            existing_profile.earth_points = request.earth_points
            existing_profile.water_points = request.water_points
            existing_profile.air_points = request.air_points
            existing_profile.fire_points = request.fire_points
            existing_profile.spirit_animal = request.spirit_animal
            existing_profile.aura_color = request.aura_color
            existing_profile.updated_at = datetime.utcnow()
            
            await db.commit()
            await db.refresh(existing_profile)
            return existing_profile
        else:
            # Create new profile
            new_profile = UserProfile(
                user_id=current_user.id,
                connection_level=request.connection_level,
                dominant_element=request.dominant_element,
                earth_points=request.earth_points,
                water_points=request.water_points,
                air_points=request.air_points,
                fire_points=request.fire_points,
                spirit_animal=request.spirit_animal,
                aura_color=request.aura_color
            )
            
            db.add(new_profile)
            await db.commit()
            await db.refresh(new_profile)
            return new_profile
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Profile creation failed: {str(e)}"
        )


@router.get("/assessment", response_model=SpiritualAssessmentResponse)
async def get_latest_assessment(
    current_user: CurrentUser,
    db: DatabaseSession
):
    """Get user's latest spiritual assessment"""
    try:
        result = await db.execute(
            select(SpiritualAssessment)
            .where(SpiritualAssessment.user_id == current_user.id)
            .order_by(SpiritualAssessment.assessment_date.desc())
        )
        assessment = result.scalar_one_or_none()
        
        if not assessment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No spiritual assessment found. Please complete your assessment first."
            )
        
        return assessment
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get assessment: {str(e)}"
        )


@router.post("/assessment", response_model=SpiritualAssessmentResponse, status_code=status.HTTP_201_CREATED)
async def create_assessment(
    request: SpiritualProfileRequest,
    current_user: CurrentUser,
    db: DatabaseSession
):
    """Create new spiritual assessment"""
    try:
        # Calculate total score
        total_score = (
            request.earth_points + 
            request.water_points + 
            request.air_points + 
            request.fire_points
        )
        
        # Create assessment
        assessment = SpiritualAssessment(
            user_id=current_user.id,
            assessment_date=datetime.utcnow(),
            total_score=total_score,
            connection_level=request.connection_level,
            dominant_element=request.dominant_element,
            earth_points=request.earth_points,
            water_points=request.water_points,
            air_points=request.air_points,
            fire_points=request.fire_points,
            spirit_animal=request.spirit_animal,
            aura_color=request.aura_color
        )
        
        db.add(assessment)
        await db.commit()
        await db.refresh(assessment)
        
        return assessment
        
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Assessment creation failed: {str(e)}"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: CurrentUser):
    """Get current user information"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_user_info(
    request: UserProfileRequest,
    current_user: CurrentUser,
    db: DatabaseSession
):
    """Update current user information"""
    try:
        # Update user fields
        if request.first_name is not None:
            current_user.first_name = request.first_name
        if request.last_name is not None:
            current_user.last_name = request.last_name
        if request.phone is not None:
            current_user.phone = request.phone
        
        current_user.updated_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(current_user)
        
        return current_user
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Profile update failed: {str(e)}"
        )


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_account(
    current_user: CurrentUser,
    db: DatabaseSession
):
    """Delete current user account"""
    try:
        # Soft delete by setting is_active to False
        current_user.is_active = False
        current_user.updated_at = datetime.utcnow()
        
        await db.commit()
        
        return None
        
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Account deletion failed: {str(e)}"
        )


@router.get("/health", status_code=status.HTTP_200_OK)
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "user-management"}
