"""
LLM Provider Registry

Manages registration and retrieval of LLM providers.
Uses a registry pattern for loose coupling and easy extensibility.
"""

from typing import Dict, Type, Optional
from app.services.llm.base import LLMProvider


class LLMProviderRegistry:
    """
    Registry for LLM providers - no factory needed.
    This allows for loose coupling and easy provider management.
    """
    
    _providers: Dict[str, Type[LLMProvider]] = {}
    _instances: Dict[str, LLMProvider] = {}
    
    @classmethod
    def register(cls, name: str, provider_class: Type[LLMProvider]) -> None:
        """
        Register a new LLM provider class
        
        Args:
            name: Provider identifier (e.g., 'ollama', 'groq')
            provider_class: The provider class to register
        """
        cls._providers[name] = provider_class
    
    @classmethod
    def get_provider_class(cls, name: str) -> Type[LLMProvider]:
        """
        Get a registered provider class
        
        Args:
            name: Provider identifier
            
        Returns:
            The provider class
            
        Raises:
            ValueError: If provider is not registered
        """
        if name not in cls._providers:
            available = list(cls._providers.keys())
            raise ValueError(
                f"Provider '{name}' not registered. Available providers: {available}"
            )
        return cls._providers[name]
    
    @classmethod
    def create_provider(cls, name: str, **kwargs) -> LLMProvider:
        """
        Create a new provider instance
        
        Args:
            name: Provider identifier
            **kwargs: Provider-specific configuration
            
        Returns:
            New provider instance
        """
        provider_class = cls.get_provider_class(name)
        return provider_class(**kwargs)
    
    @classmethod
    def get_or_create_provider(cls, name: str, **kwargs) -> LLMProvider:
        """
        Get existing provider instance or create new one
        
        Args:
            name: Provider identifier
            **kwargs: Provider-specific configuration
            
        Returns:
            Provider instance (existing or new)
        """
        if name not in cls._instances:
            cls._instances[name] = cls.create_provider(name, **kwargs)
        return cls._instances[name]
    
    @classmethod
    def list_providers(cls) -> list[str]:
        """Get list of all registered provider names"""
        return list(cls._providers.keys())
    
    @classmethod
    def is_registered(cls, name: str) -> bool:
        """Check if a provider is registered"""
        return name in cls._providers
    
    @classmethod
    def clear_instances(cls) -> None:
        """Clear all provider instances (useful for testing)"""
        for instance in cls._instances.values():
            if hasattr(instance, 'close'):
                try:
                    instance.close()
                except Exception:
                    pass
        cls._instances.clear()
    
    @classmethod
    def unregister(cls, name: str) -> None:
        """
        Unregister a provider (useful for testing or dynamic loading)
        
        Args:
            name: Provider identifier to unregister
        """
        if name in cls._providers:
            del cls._providers[name]
        
        if name in cls._instances:
            instance = cls._instances[name]
            if hasattr(instance, 'close'):
                try:
                    instance.close()
                except Exception:
                    pass
            del cls._instances[name]


# Global registry instance
registry = LLMProviderRegistry()
