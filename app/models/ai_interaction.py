"""
AI Interaction Models for Soul Sync

These models track all AI conversations, responses, and enable intelligent personalization.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from .base import Base


class AIInteraction(Base):
    """Main AI conversation session"""
    __tablename__ = "ai_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Feature context (matches frontend AI components)
    feature_type = Column(String(50), nullable=False)  # meditation, journal, divination, wisdom, companion, assessment
    
    # Session metadata
    session_id = Column(String(255), nullable=True)  # For grouping related interactions
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    ended_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True)
    
    # User context at time of interaction
    user_context = Column(JSON, nullable=True)  # Current emotional state, recent activities, etc.
    
    # Relationships
    user = relationship("User", back_populates="ai_interactions")
    responses = relationship("AIResponse", back_populates="interaction")
    
    def __repr__(self):
        return f"<AIInteraction(user_id={self.user_id}, feature={self.feature_type}, active={self.is_active})>"


class AIResponse(Base):
    """Individual AI response within a conversation"""
    __tablename__ = "ai_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("ai_interactions.id"), nullable=False)
    
    # User input that triggered this response
    user_input = Column(Text, nullable=False)
    user_input_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # AI response details
    ai_response = Column(Text, nullable=False)
    response_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    
    # LLM metadata
    llm_provider = Column(String(50), nullable=False)  # ollama, groq
    llm_model = Column(String(100), nullable=False)  # llama3.2:3b, gpt-4, claude-3-5-sonnet
    llm_parameters = Column(JSON, nullable=True)  # temperature, max_tokens, etc.
    
    # Personalization context
    user_profile_snapshot = Column(JSON, nullable=True)  # Profile state when response was generated
    personalization_factors = Column(JSON, nullable=True)  # Which profile elements influenced the response
    
    # Response quality metrics
    response_length = Column(Integer, nullable=True)
    processing_time_ms = Column(Float, nullable=True)
    user_satisfaction_score = Column(Integer, nullable=True)  # 1-5 rating if user provides feedback
    
    # Caching information
    cache_key = Column(String(255), nullable=True, index=True)  # For Redis caching
    is_cached = Column(Boolean, default=False)
    cache_hit_count = Column(Integer, default=0)
    
    # Relationships
    interaction = relationship("AIInteraction", back_populates="responses")
    
    def __repr__(self):
        return f"<AIResponse(interaction_id={self.interaction_id}, provider={self.llm_provider}, cached={self.is_cached})>"
