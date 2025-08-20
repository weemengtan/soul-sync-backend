"""
Authentication Service for Soul Sync

Handles user authentication, JWT token management, password hashing, and security features.
"""

import jwt
import bcrypt
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status

from app.core.config import settings
from app.models.user import User, UserAuthToken
from app.core.database import get_async_db


class AuthService:
    """Service for user authentication and security"""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = settings.ALGORITHM
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        return password_hash.decode('utf-8')
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def create_refresh_token(self) -> str:
        """Create secure refresh token"""
        return secrets.token_urlsafe(64)
    
    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
    
    async def authenticate_user(self, email: str, password: str, db: AsyncSession) -> Optional[User]:
        """Authenticate user with email and password"""
        try:
            # Find user by email
            result = await db.execute(select(User).where(User.email == email))
            user = result.scalar_one_or_none()
            
            if not user:
                return None
            
            # Check if account is locked
            if user.locked_until and user.locked_until > datetime.utcnow():
                raise HTTPException(
                    status_code=status.HTTP_423_LOCKED,
                    detail=f"Account is locked until {user.locked_until}"
                )
            
            # Verify password
            if not self.verify_password(password, user.password_hash):
                # Increment failed login attempts
                user.failed_login_attempts += 1
                
                # Lock account after 5 failed attempts
                if user.failed_login_attempts >= 5:
                    user.locked_until = datetime.utcnow() + timedelta(minutes=30)
                    await db.commit()
                    raise HTTPException(
                        status_code=status.HTTP_423_LOCKED,
                        detail="Account locked due to multiple failed login attempts"
                    )
                
                await db.commit()
                return None
            
            # Reset failed login attempts on successful login
            user.failed_login_attempts = 0
            user.last_login = datetime.utcnow()
            await db.commit()
            
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Authentication error: {str(e)}"
            )
    
    async def create_user_auth_tokens(self, user: User, device_info: Optional[Dict] = None, db: AsyncSession = None) -> Tuple[str, str]:
        """Create access and refresh tokens for user"""
        try:
            # Create access token
            access_token = self.create_access_token(
                data={"sub": str(user.id), "email": user.email, "is_active": user.is_active}
            )
            
            # Create refresh token
            refresh_token = self.create_refresh_token()
            
            # Store refresh token in database
            if db:
                auth_token = UserAuthToken(
                    user_id=user.id,
                    refresh_token=refresh_token,
                    device_info=device_info,
                    expires_at=datetime.utcnow() + timedelta(days=30)  # 30 days
                )
                db.add(auth_token)
                await db.commit()
            
            return access_token, refresh_token
            
        except Exception as e:
            if db:
                await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Token creation error: {str(e)}"
            )
    
    async def refresh_access_token(self, refresh_token: str, db: AsyncSession) -> str:
        """Refresh access token using refresh token"""
        try:
            # Find active refresh token
            result = await db.execute(
                select(UserAuthToken).where(
                    UserAuthToken.refresh_token == refresh_token,
                    UserAuthToken.is_active == True,
                    UserAuthToken.expires_at > datetime.utcnow()
                )
            )
            auth_token = result.scalar_one_or_none()
            
            if not auth_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired refresh token"
                )
            
            # Get user
            result = await db.execute(select(User).where(User.id == auth_token.user_id))
            user = result.scalar_one_or_none()
            
            if not user or not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found or inactive"
                )
            
            # Update last used timestamp
            auth_token.last_used_at = datetime.utcnow()
            await db.commit()
            
            # Create new access token
            access_token = self.create_access_token(
                data={"sub": str(user.id), "email": user.email, "is_active": user.is_active}
            )
            
            return access_token
            
        except HTTPException:
            raise
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Token refresh error: {str(e)}"
            )
    
    async def revoke_refresh_token(self, refresh_token: str, db: AsyncSession) -> bool:
        """Revoke a refresh token"""
        try:
            result = await db.execute(
                select(UserAuthToken).where(UserAuthToken.refresh_token == refresh_token)
            )
            auth_token = result.scalar_one_or_none()
            
            if auth_token:
                auth_token.is_active = False
                await db.commit()
                return True
            
            return False
            
        except Exception as e:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Token revocation error: {str(e)}"
            )
    
    async def get_current_user(self, token: str, db: AsyncSession) -> User:
        """Get current user from JWT token"""
        try:
            payload = self.verify_token(token)
            user_id = payload.get("sub")
            
            if user_id is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token payload"
                )
            
            result = await db.execute(select(User).where(User.id == int(user_id)))
            user = result.scalar_one_or_none()
            
            if user is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )
            
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Inactive user"
                )
            
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Token validation error: {str(e)}"
            )


# Global auth service instance
auth_service = AuthService()
