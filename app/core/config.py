"""
Core Configuration for Soul Sync

Manages environment variables, application settings, and configuration validation.
"""

import os
from typing import List, Optional, Dict
from pydantic_settings import BaseSettings
from pydantic import validator


class Settings(BaseSettings):
    """Application settings with validation"""
    
    # Application
    APP_NAME: str = "Soul Sync Backend"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Database
    DATABASE_URL: str = ""
    DATABASE_SYNC_URL: str = ""
    
    # Redis
    REDIS_URL: str = ""
    CACHE_TTL: int = 300  # 5 minutes default
    LLM_CACHE_TTL: int = 1800  # 30 minutes for general LLM responses
    
    # Enhanced LLM Caching Strategy
    LLM_CACHE_EXACT_TTL: int = 3600      # 1 hour for exact matches
    LLM_CACHE_SIMILAR_TTL: int = 900     # 15 minutes for similar responses
    LLM_CACHE_PERSONAL_TTL: int = 300    # 5 minutes for personal guidance
    
    # Similarity Thresholds for Cost Optimization
    LLM_SIMILARITY_EXACT: float = 1.0    # 100% - Always use cache
    LLM_SIMILARITY_VERY_HIGH: float = 0.9  # 90% - Use cache + minimal enhancement
    LLM_SIMILARITY_HIGH: float = 0.8     # 80% - Use cache + small enhancement
    LLM_SIMILARITY_MEDIUM: float = 0.7   # 70% - Fresh generation (current threshold)
    
    # Question Categorization for Smart TTL
    LLM_QUESTION_CATEGORIES: Dict[str, int] = {
        "meditation_basics": 3600,        # 1 hour - stable concepts
        "spiritual_concepts": 1800,       # 30 minutes - moderate stability
        "personal_guidance": 300,         # 5 minutes - highly personal
        "technical_info": 1800,           # 30 minutes - technical details
        "daily_practices": 900,           # 15 minutes - daily routines
        "life_advice": 600,               # 10 minutes - life guidance
    }
    
    # LLM Configuration
    LLM_PROVIDER: str = "ollama"  # ollama, groq
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:latest"
    
    # Groq Configuration
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL: str = "llama-3.1-8b-instant"
    
    # Security
    SECRET_KEY: str = "your_secret_key_here_change_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = []
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_SQL: bool = False  # Disable SQL logging in production
    LOG_ACCESS: bool = False  # Disable access logging in production
    
    @validator("LLM_PROVIDER")
    def validate_llm_provider(cls, v):
        allowed = ["ollama", "groq"]
        if v not in allowed:
            raise ValueError(f"LLM_PROVIDER must be one of {allowed}")
        return v
    
    @validator("ENVIRONMENT")
    def validate_environment(cls, v):
        allowed = ["development", "staging", "production"]
        if v not in allowed:
            raise ValueError(f"ENVIRONMENT must be one of {allowed}")
        return v
    
    @validator("DEBUG")
    def validate_debug(cls, v, values):
        if values.get("ENVIRONMENT") == "production" and v:
            raise ValueError("DEBUG cannot be True in production environment")
        return v
    
    @validator("GROQ_API_KEY")
    def validate_groq_key(cls, v, values):
        if values.get("LLM_PROVIDER") == "groq" and not v:
            raise ValueError("GROQ_API_KEY is required when LLM_PROVIDER is groq")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings


def get_llm_config():
    """Get LLM configuration from settings"""
    from app.core.llm_config import LLMConfig, OllamaConfig, GroqConfig
    
    # Build provider-specific configs
    # Always create Ollama config for development use
    ollama_config = OllamaConfig(
        base_url=settings.OLLAMA_BASE_URL,
        model=settings.OLLAMA_MODEL
    )
    
    groq_config = None
    if settings.LLM_PROVIDER == "groq" or settings.GROQ_API_KEY:
        groq_config = GroqConfig(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL
        )
    
    return LLMConfig(
        provider=settings.LLM_PROVIDER,
        ollama=ollama_config,
        groq=groq_config,
        cache_ttl=settings.LLM_CACHE_TTL
    )


# Feature flags
def is_development() -> bool:
    """Check if running in development mode"""
    return settings.ENVIRONMENT == "development"


def is_production() -> bool:
    """Check if running in production mode"""
    return settings.ENVIRONMENT == "production"


def is_ollama_enabled() -> bool:
    """Check if Ollama is the current LLM provider"""
    return settings.LLM_PROVIDER == "ollama"


def is_groq_enabled() -> bool:
    """Check if Groq is the current LLM provider"""
    return settings.LLM_PROVIDER == "groq"
