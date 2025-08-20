"""
Progress Tracking Models for Soul Sync

These models track spiritual growth, milestones, and user progress across all features.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from .base import Base


class Progress(Base):
    """Overall spiritual progress tracking for each user"""
    __tablename__ = "progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Spiritual growth metrics
    total_meditation_minutes = Column(Integer, default=0)
    total_journal_entries = Column(Integer, default=0)
    total_divination_readings = Column(Integer, default=0)
    current_streak_days = Column(Integer, default=0)
    longest_streak_days = Column(Integer, default=0)
    
    # Feature-specific progress
    meditation_level = Column(String(50), default="beginner")  # beginner, intermediate, advanced
    journal_consistency_score = Column(Float, default=0.0)  # 0.0 to 1.0
    divination_experience_level = Column(String(50), default="novice")  # novice, experienced, master
    
    # Spiritual development tracking
    spiritual_awareness_score = Column(Float, default=0.0)  # 0.0 to 10.0
    emotional_balance_score = Column(Float, default=0.0)  # 0.0 to 10.0
    mindfulness_practice_score = Column(Float, default=0.0)  # 0.0 to 10.0
    
    # Progress metadata
    last_activity_date = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="progress")
    milestones = relationship("Milestone", back_populates="progress")
    sessions = relationship("Session", back_populates="progress")
    
    def __repr__(self):
        return f"<Progress(user_id={self.user_id}, streak={self.current_streak_days}, level={self.meditation_level})>"


class Milestone(Base):
    """Spiritual growth milestones and achievements"""
    __tablename__ = "milestones"
    
    id = Column(Integer, primary_key=True, index=True)
    progress_id = Column(Integer, ForeignKey("progress.id"), nullable=False)
    
    # Milestone details
    milestone_type = Column(String(50), nullable=False)  # meditation, journal, divination, spiritual_growth
    milestone_name = Column(String(255), nullable=False)  # "First 7-day streak", "100 meditation minutes", etc.
    milestone_description = Column(Text, nullable=True)
    
    # Achievement criteria
    criteria_type = Column(String(50), nullable=False)  # streak, count, score, time
    criteria_value = Column(Integer, nullable=False)  # 7 days, 100 entries, 8.5 score, etc.
    current_value = Column(Integer, default=0)
    
    # Achievement status
    is_achieved = Column(Boolean, default=False)
    achieved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Milestone metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    progress = relationship("Progress", back_populates="milestones")
    
    def __repr__(self):
        return f"<Milestone(type={self.milestone_type}, name={self.milestone_name}, achieved={self.is_achieved})>"


class Session(Base):
    """Individual feature sessions (meditation, journal, divination)"""
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    progress_id = Column(Integer, ForeignKey("progress.id"), nullable=False)
    
    # Session details
    session_type = Column(String(50), nullable=False)  # meditation, journal, divination
    session_name = Column(String(255), nullable=True)
    session_description = Column(Text, nullable=True)
    
    # Session metrics
    duration_minutes = Column(Integer, nullable=True)  # For meditation sessions
    content_length = Column(Integer, nullable=True)  # For journal entries
    complexity_level = Column(String(50), nullable=True)  # beginner, intermediate, advanced
    
    # Session data
    session_data = Column(JSON, nullable=True)  # Feature-specific data (meditation type, journal content, etc.)
    
    # Quality metrics
    user_rating = Column(Integer, nullable=True)  # 1-5 rating
    completion_rate = Column(Float, nullable=True)  # 0.0 to 1.0
    
    # Session metadata
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    progress = relationship("Progress", back_populates="sessions")
    
    def __repr__(self):
        return f"<Session(user_id={self.user_id}, type={self.session_type}, duration={self.duration_minutes}min)>"
