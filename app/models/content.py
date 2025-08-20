"""
Content Models for Soul Sync

These models store the actual content for meditation sessions, journal entries, and divination readings.
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from .base import Base


class MeditationSession(Base):
    """Detailed meditation session data"""
    __tablename__ = "meditation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    
    # Meditation type and style
    meditation_type = Column(String(100), nullable=False)  # mindfulness, loving-kindness, body-scan, etc.
    meditation_style = Column(String(100), nullable=True)  # guided, silent, music, nature sounds
    chakra_focus = Column(String(100), nullable=True)  # root, sacral, solar_plexus, heart, throat, third_eye, crown
    
    # Session details
    target_duration_minutes = Column(Integer, nullable=False)
    actual_duration_minutes = Column(Integer, nullable=True)
    guided_audio_url = Column(String(500), nullable=True)
    background_music_url = Column(String(500), nullable=True)
    
    # Session experience
    focus_level_start = Column(Integer, nullable=True)  # 1-10 scale
    focus_level_end = Column(Integer, nullable=True)  # 1-10 scale
    emotional_state_before = Column(String(100), nullable=True)
    emotional_state_after = Column(String(100), nullable=True)
    
    # Personalization context
    elemental_focus = Column(String(50), nullable=True)  # earth, water, air, fire
    spirit_animal_guidance = Column(Boolean, default=False)
    aura_color_enhancement = Column(Boolean, default=False)
    
    # Session metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("Session")
    
    def __repr__(self):
        return f"<MeditationSession(type={self.meditation_type}, duration={self.target_duration_minutes}min)>"


class JournalEntry(Base):
    """Detailed journal entry data with emotional analysis"""
    __tablename__ = "journal_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    
    # Entry content
    entry_title = Column(String(255), nullable=True)
    entry_content = Column(Text, nullable=False)
    entry_summary = Column(Text, nullable=True)  # AI-generated summary
    
    # Emotional analysis
    primary_emotion = Column(String(100), nullable=True)  # joy, sadness, anger, fear, surprise, etc.
    emotional_intensity = Column(Integer, nullable=True)  # 1-10 scale
    emotional_tags = Column(JSON, nullable=True)  # [emotion1, emotion2, emotion3]
    
    # Life context
    life_area = Column(String(100), nullable=True)  # work, relationships, health, spirituality, etc.
    stress_level = Column(Integer, nullable=True)  # 1-10 scale
    gratitude_points = Column(Text, nullable=True)  # What user is grateful for
    
    # AI insights
    ai_insights = Column(JSON, nullable=True)  # AI-generated insights and patterns
    growth_opportunities = Column(Text, nullable=True)  # AI-suggested growth areas
    ritual_suggestions = Column(JSON, nullable=True)  # AI-suggested spiritual practices
    
    # Personalization context
    elemental_emotional_pattern = Column(String(50), nullable=True)  # How user's element affects emotions
    spirit_animal_wisdom = Column(Text, nullable=True)  # Spirit animal guidance for this entry
    
    # Entry metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("Session")
    
    def __repr__(self):
        return f"<JournalEntry(emotion={self.primary_emotion}, intensity={self.emotional_intensity})>"


class DivinationReading(Base):
    """Detailed divination reading data"""
    __tablename__ = "divination_readings"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False)
    
    # Reading type and system
    divination_system = Column(String(100), nullable=False)  # tarot, iching, runes, astrology, numerology, palmistry, face
    reading_type = Column(String(100), nullable=True)  # daily, relationship, career, spiritual, general
    
    # Reading content
    question_asked = Column(Text, nullable=False)
    cards_drawn = Column(JSON, nullable=True)  # For tarot: [{card_name, position, meaning}]
    hexagram_numbers = Column(JSON, nullable=True)  # For I Ching: [number1, number2]
    rune_selections = Column(JSON, nullable=True)  # For runes: [rune1, rune2, rune3]
    
    # Interpretation
    ai_interpretation = Column(Text, nullable=False)
    spiritual_guidance = Column(Text, nullable=True)
    practical_advice = Column(Text, nullable=True)
    ritual_recommendations = Column(JSON, nullable=True)  # Suggested spiritual practices
    
    # Personalization context
    elemental_system_selection = Column(String(50), nullable=True)  # Why this system was chosen for user
    spirit_animal_oracle = Column(Text, nullable=True)  # Spirit animal guidance for this reading
    aura_color_insights = Column(Text, nullable=True)  # Aura color specific guidance
    
    # Reading metadata
    reading_duration_minutes = Column(Integer, nullable=True)
    user_satisfaction = Column(Integer, nullable=True)  # 1-5 rating
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    session = relationship("Session")
    
    def __repr__(self):
        return f"<DivinationReading(system={self.divination_system}, type={self.reading_type})>"
