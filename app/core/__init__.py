"""
Core Configuration Package for Soul Sync

This package contains all core configuration, database, and cache setup.
"""

from .config import settings, get_settings, is_development, is_production, is_ollama_enabled, is_groq_enabled
from .database import get_async_db, get_sync_db, init_db, close_db, check_db_health
from .exceptions import SoulSyncException, ValidationException, AuthenticationException, AuthorizationException
from .cache import llm_cache, close_redis, check_cache_health
from .llm_config import LLMConfig, LLMProviderType, OllamaConfig, GroqConfig
from .constants import (
    FeatureType, ElementalType, SpiritAnimal, AuraColor, LLMProvider,
    SessionType, MilestoneType, DivinationSystem, TableNames, CacheKeys,
    StatusMessages, ValidationLimits
)

__all__ = [
    "settings",
    "get_settings",
    "is_development",
    "is_production",
    "is_ollama_enabled",
    "is_groq_enabled",
    "get_async_db",
    "get_sync_db",
    "init_db",
    "close_db",
    "close_redis",
    "check_db_health",
    "check_cache_health",
    "SoulSyncException",
    "ValidationException",
    "AuthenticationException",
    "AuthorizationException",
    "llm_cache",
    "LLMConfig",
    "LLMProviderType",
    "OllamaConfig",
    "GroqConfig",
    # Constants
    "FeatureType",
    "ElementalType",
    "SpiritAnimal",
    "AuraColor",
    "LLMProvider",
    "SessionType",
    "MilestoneType",
    "DivinationSystem",
    "TableNames",
    "CacheKeys",
    "StatusMessages",
    "ValidationLimits"
]
