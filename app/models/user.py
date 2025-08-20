"""
User Models for Soul Sync

These models capture the complete spiritual profile created during the 12-step onboarding process.
Enhanced with proper authentication and security features.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from .base import Base


class User(Base):
    """Main user account model with authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=True)
    phone = Column(String(20), nullable=True)
    
    # Authentication fields
    password_hash = Column(String(255), nullable=False)  # bcrypt hashed password
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)  # Email verification
    email_verification_token = Column(String(255), nullable=True)
    password_reset_token = Column(String(255), nullable=True)
    password_reset_expires = Column(DateTime(timezone=True), nullable=True)
    
    # Security fields
    last_login = Column(DateTime(timezone=True), nullable=True)
    failed_login_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    spiritual_assessment = relationship("SpiritualAssessment", back_populates="user", uselist=False)
    ai_interactions = relationship("AIInteraction", back_populates="user")
    sessions = relationship("Session", back_populates="user")
    progress = relationship("Progress", back_populates="user")
    auth_tokens = relationship("UserAuthToken", back_populates="user")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_user_email_active', 'email', 'is_active'),
        Index('idx_user_username_active', 'username', 'is_active'),
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, is_active={self.is_active})>"


class UserAuthToken(Base):
    """JWT refresh tokens for user authentication"""
    __tablename__ = "user_auth_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Token fields
    refresh_token = Column(String(500), nullable=False, unique=True)
    device_info = Column(JSON, nullable=True)  # Browser, OS, IP, etc.
    is_active = Column(Boolean, default=True)
    
    # Security fields
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="auth_tokens")
    
    # Indexes
    __table_args__ = (
        Index('idx_auth_token_user', 'user_id', 'is_active'),
        Index('idx_auth_token_refresh', 'refresh_token'),
    )
    
    def __repr__(self):
        return f"<UserAuthToken(user_id={self.user_id}, expires_at={self.expires_at})>"


class UserProfile(Base):
    """Spiritual profile created during onboarding"""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Spiritual Connection Level (1-10 scale from onboarding)
    connection_level = Column(Integer, nullable=False, default=5)
    
    # Elemental Nature (calculated from 5 spiritual assessment questions)
    dominant_element = Column(String(20), nullable=False)  # earth, water, air, fire
    earth_points = Column(Integer, default=0)
    water_points = Column(Integer, default=0)
    air_points = Column(Integer, default=0)
    fire_points = Column(Integer, default=0)
    
    # Spirit Animal (from 3 personality insight questions)
    spirit_animal = Column(String(50), nullable=False)  # wolf, owl, butterfly, turtle, dragon, eagle
    
    # Aura Color (from 3 personality insight questions)
    aura_color = Column(String(50), nullable=False)  # indigo, violet, green, blue, red, orange, yellow
    
    # Profile metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id}, element={self.dominant_element}, animal={self.spirit_animal}, color={self.aura_color})>"


class SpiritualAssessment(Base):
    """Detailed responses from the 12-step spiritual assessment"""
    __tablename__ = "spiritual_assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Account Creation & Setup (Steps 1-4)
    account_data = Column(JSON, nullable=True)  # {name, email, phone, device_integration}
    
    # Spiritual Assessment (Steps 5-9) - 5 questions
    meditation_experience = Column(String(50), nullable=True)  # beginner, intermediate, advanced
    stress_response = Column(String(50), nullable=True)  # how user handles challenges
    spiritual_practice_preferences = Column(JSON, nullable=True)  # [nature, energy, intuition, study]
    life_goals = Column(JSON, nullable=True)  # [peace, purpose, wisdom, healing]
    energy_preferences = Column(JSON, nullable=True)  # [alone_time, learning, creating, connecting]
    
    # Personality Insights (Steps 10-12) - 3 questions
    decision_making_style = Column(String(50), nullable=True)  # intuition, analysis, heart, experience
    challenge_response = Column(String(50), nullable=True)  # persistence, adaptation, perspective, trust
    communication_style = Column(String(50), nullable=True)  # direct, thoughtful, empathetic, inspiring
    
    # Assessment metadata
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="spiritual_assessment")
    
    def __repr__(self):
        return f"<SpiritualAssessment(user_id={self.user_id}, completed={self.completed_at is not None})>"
