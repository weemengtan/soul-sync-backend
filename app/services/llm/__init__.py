"""
LLM Service Factory

Creates and manages LLM services based on configuration.
Automatically selects the appropriate provider and handles initialization.
"""

from typing import Optional, AsyncGenerator, Dict, Any
from app.core.llm_config import LLMConfig, LLMProviderType
from app.services.llm.registry import registry
from app.services.llm.base import LLMProvider, LLMRequest, LLMResponse
from app.services.llm.ollama import OllamaProvider
from app.services.llm.groq import GroqProvider


class LLMService:
    """Main LLM service that delegates to configured provider"""
    
    def __init__(self, provider=None):
        """
        Initialize LLM service
        
        Args:
            provider: LLM provider instance (if None, creates from config)
        """
        if provider is None:
            # Create provider directly to avoid circular dependency
            from app.core.config import get_llm_config
            config = get_llm_config()
            
            # Register providers if not already registered
            if not registry.is_registered("ollama"):
                registry.register("ollama", OllamaProvider)
            
            if not registry.is_registered("groq"):
                registry.register("groq", GroqProvider)
            
            # Create provider based on configuration
            provider_name = config.provider.value
            
            if provider_name == "ollama":
                if not config.ollama:
                    raise ValueError("Ollama configuration is required when using Ollama provider")
                self.llm_provider = OllamaProvider(config.ollama)
                
            elif provider_name == "groq":
                if not config.groq:
                    raise ValueError("Groq configuration is required when using Groq provider")
                self.llm_provider = GroqProvider(config.groq)
                
            else:
                available = [p.value for p in config.get_available_providers()]
                raise ValueError(f"Unsupported provider '{provider_name}'. Available: {available}")
        else:
            self.llm_provider = provider
        
        self.provider_name = self.llm_provider.provider_name
    
    async def stream_response(
        self,
        prompt: str,
        feature_type: str,
        user_profile: Dict[str, Any]
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Stream response from configured LLM provider
        
        Args:
            prompt: The personalized prompt
            feature_type: Type of feature (meditation, journal, divination, etc.)
            user_profile: User's spiritual profile for personalization
            
        Yields:
            Streaming response chunks with personalization and metadata
        """
        try:
            # Create standardized request
            request = LLMRequest(
                prompt=prompt,
                feature_type=feature_type,
                user_profile=user_profile,
                stream=True
            )
            
            # Use configured provider
            async for response in self.llm_provider.generate(request):
                # Convert to legacy format for backward compatibility
                yield {
                    "content": response.content,
                    "is_complete": response.is_complete,
                    "personalization_factors": {
                        "element": user_profile.get("dominantElement"),
                        "spirit_animal": user_profile.get("spiritAnimal"),
                        "aura_color": user_profile.get("auraColor")
                    },
                    "llm_metadata": {
                        "provider": self.provider_name,
                        "model": self.llm_provider.model_name,
                        "feature_type": feature_type,
                        "cached": response.cached,
                        **response.llm_metadata
                    }
                }
                
        except Exception as e:
            # Fallback to error response if provider fails
            yield {
                "content": f"Error: {str(e)}",
                "is_complete": True,
                "personalization_factors": {
                    "element": user_profile.get("dominantElement"),
                    "spirit_animal": user_profile.get("spiritAnimal"),
                    "aura_color": user_profile.get("auraColor")
                },
                "llm_metadata": {
                    "provider": self.provider_name,
                    "model": self.llm_provider.model_name,
                    "feature_type": feature_type,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
            }
    
    async def generate_single_response(
        self,
        prompt: str,
        feature_type: str,
        user_profile: Dict[str, Any]
    ) -> str:
        """
        Generate a single complete response (non-streaming)
        
        Args:
            prompt: The personalized prompt
            feature_type: Type of feature
            user_profile: User's spiritual profile
            
        Returns:
            Complete response text
        """
        try:
            # Create standardized request
            request = LLMRequest(
                prompt=prompt,
                feature_type=feature_type,
                user_profile=user_profile,
                stream=False
            )
            
            # Use configured provider
            response = None
            async for resp in self.llm_provider.generate(request):
                response = resp
                break  # Should only be one response for non-streaming
            
            if response:
                return response.content
            else:
                return "No response generated"
                
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    async def health_check(self) -> Dict[str, Any]:
        """Health check for LLM service"""
        try:
            health_status = await self.llm_provider.health_check()
            return {
                "service": "llm",
                "status": health_status.status,
                "provider": health_status.provider,
                "model": health_status.model,
                "response_time_ms": health_status.response_time_ms,
                "last_check": health_status.last_check,
                "error": health_status.error_message
            }
        except Exception as e:
            return {
                "service": "llm",
                "status": "unhealthy",
                "error": str(e),
                "provider": self.provider_name,
                "error_type": type(e).__name__
            }
    
    async def close(self) -> None:
        """Clean up resources"""
        if hasattr(self.llm_provider, 'close'):
            await self.llm_provider.close()


def create_llm_service(config: Optional[LLMConfig] = None) -> LLMService:
    """
    Create LLM service based on configuration
    
    Args:
        config: LLM configuration (if None, uses default from settings)
        
    Returns:
        Configured LLM service
        
    Raises:
        ValueError: If provider configuration is invalid
        ImportError: If required dependencies are missing
    """
    if config is None:
        from app.core.config import get_llm_config
        config = get_llm_config()
    
    # Register providers if not already registered
    if not registry.is_registered("ollama"):
        registry.register("ollama", OllamaProvider)
    
    if not registry.is_registered("groq"):
        registry.register("groq", GroqProvider)
    
    # Create provider based on configuration
    provider_name = config.provider.value
    
    if provider_name == "ollama":
        if not config.ollama:
            raise ValueError("Ollama configuration is required when using Ollama provider")
        
        provider = OllamaProvider(config.ollama)
        
    elif provider_name == "groq":
        if not config.groq:
            raise ValueError("Groq configuration is required when using Groq provider")
        
        provider = GroqProvider(config.groq)
        
    else:
        available = [p.value for p in config.get_available_providers()]
        raise ValueError(f"Unsupported provider '{provider_name}'. Available: {available}")
    
    return LLMService(provider)


def get_llm_provider(provider_name: str, config: Optional[LLMConfig] = None) -> LLMProvider:
    """
    Get a specific LLM provider instance
    
    Args:
        provider_name: Name of the provider to get
        config: LLM configuration
        
    Returns:
        LLM provider instance
    """
    if config is None:
        from app.core.config import get_llm_config
        config = get_llm_config()
    
    # Register providers if not already registered
    if not registry.is_registered("ollama"):
        registry.register("ollama", OllamaProvider)
    
    if not registry.is_registered("groq"):
        registry.register("groq", GroqProvider)
    
    if provider_name == "ollama":
        if not config.ollama:
            raise ValueError("Ollama configuration is required")
        return OllamaProvider(config.ollama)
        
    elif provider_name == "groq":
        if not config.groq:
            raise ValueError("Groq configuration is required")
        return GroqProvider(config.groq)
        
    else:
        raise ValueError(f"Provider '{provider_name}' not supported")


def list_available_providers() -> list[str]:
    """Get list of all available provider names"""
    # Ensure providers are registered
    if not registry.is_registered("ollama"):
        registry.register("ollama", OllamaProvider)
    
    if not registry.is_registered("groq"):
        registry.register("groq", GroqProvider)
    
    return registry.list_providers()


# Auto-register providers when module is imported
registry.register("ollama", OllamaProvider)
registry.register("groq", GroqProvider)

# Export main classes and functions
__all__ = [
    "LLMService",
    "create_llm_service",
    "get_llm_provider", 
    "list_available_providers"
]
