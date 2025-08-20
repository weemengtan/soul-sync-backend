"""
Base LLM Provider Implementation

Provides common functionality and fallback responses for LLM providers.
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any, Protocol, Optional
from app.core import FeatureType
from app.core.prompts import get_fallback_response


class LLMRequest:
    """Request for LLM generation"""
    
    def __init__(
        self,
        prompt: str,
        feature_type: str,
        user_profile: Dict[str, Any] = None,
        stream: bool = False,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        self.prompt = prompt
        self.feature_type = feature_type
        self.user_profile = user_profile or {}
        self.stream = stream
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.kwargs = kwargs


class LLMResponse:
    """Response from LLM generation"""
    
    def __init__(
        self,
        content: str,
        is_complete: bool = False,
        cached: bool = False,
        personalization_factors: Dict[str, Any] = None,
        llm_metadata: Dict[str, Any] = None
    ):
        self.content = content
        self.is_complete = is_complete
        self.cached = cached
        self.personalization_factors = personalization_factors or {}
        self.llm_metadata = llm_metadata or {}


class LLMHealthStatus:
    """Health status of LLM provider"""
    
    def __init__(
        self,
        healthy: bool,
        provider_name: str,
        model_name: str,
        response_time: float = None,
        error_message: str = None
    ):
        self.healthy = healthy
        self.provider_name = provider_name
        self.model_name = model_name
        self.response_time = response_time
        self.error_message = error_message


class LLMProvider(Protocol):
    """
    Protocol for LLM providers - no inheritance required.
    This allows for better flexibility and easier testing.
    """
    
    async def generate(self, request: LLMRequest) -> AsyncGenerator[LLMResponse, None]:
        """Generate response from the LLM provider"""
        ...
    
    async def health_check(self) -> LLMHealthStatus:
        """Check the health status of the provider"""
        ...
    
    async def close(self) -> None:
        """Clean up resources"""
        ...
    
    @property
    def provider_name(self) -> str:
        """Get the name of this provider"""
        ...
    
    @property
    def model_name(self) -> str:
        """Get the model name being used"""
        ...


class BaseLLMProvider(ABC):
    """
    Abstract base class providing common functionality for LLM providers.
    Providers can inherit from this or implement the Protocol directly.
    """
    
    def __init__(self, provider_name: str, model_name: str):
        self._provider_name = provider_name
        self._model_name = model_name
    
    @property
    def provider_name(self) -> str:
        return self._provider_name
    
    @property
    def model_name(self) -> str:
        return self._model_name
    
    def _get_feature_specific_parameters(self, feature_type: str) -> Dict[str, Any]:
        """Get feature-specific parameters for optimal AI responses"""
        base_params = {
            "temperature": 0.7,
            "top_p": 0.9,
            "max_tokens": 500,
            "repeat_penalty": 1.1
        }
        
        # Feature-specific optimizations
        if feature_type == FeatureType.MEDITATION:
            return {
                **base_params,
                "temperature": 0.6,  # More focused and consistent
                "top_p": 0.85,       # Slightly more deterministic
                "max_tokens": 600,    # Longer responses for detailed guidance
                "repeat_penalty": 1.15
            }
        elif feature_type == FeatureType.JOURNAL:
            return {
                **base_params,
                "temperature": 0.75,  # Slightly more creative for emotional guidance
                "top_p": 0.92,       # More diverse emotional expression
                "max_tokens": 700,    # Longer responses for deep reflection
                "repeat_penalty": 1.1
            }
        elif feature_type == FeatureType.DIVINATION:
            return {
                **base_params,
                "temperature": 0.8,   # More creative and mystical
                "top_p": 0.95,       # More diverse spiritual expression
                "max_tokens": 800,    # Longer responses for detailed readings
                "repeat_penalty": 1.05  # Allow some repetition for mystical effect
            }
        else:
            return base_params
    
    def _create_fallback_response(self, feature_type: str) -> str:
        """Create fallback responses when the provider is unavailable"""
        return get_fallback_response(feature_type)
    
    async def close(self) -> None:
        """Default implementation - override if cleanup is needed"""
        pass
