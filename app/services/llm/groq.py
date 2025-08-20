"""
Groq LLM Provider

Implements the LLMProvider protocol for Groq cloud-based models.
Provides streaming and non-streaming responses with feature-specific optimization.
"""

import asyncio
import logging
from typing import AsyncGenerator, Dict, Any, Optional
from datetime import datetime
import time

try:
    import groq
except ImportError:
    groq = None

from app.services.llm.base import (
    BaseLLMProvider, 
    LLMRequest, 
    LLMResponse, 
    LLMHealthStatus,
    FeatureType
)
from app.core.llm_config import GroqConfig


class GroqProvider(BaseLLMProvider):
    """Groq provider for AI interactions using cloud-based models"""
    
    def __init__(self, config: GroqConfig):
        super().__init__("groq", config.model)
        self.config = config
        
        if groq is None:
            raise ImportError(
                "Groq library not installed. Install with: pip install groq"
            )
        
        self.client = groq.Groq(
            api_key=config.api_key,
            base_url=config.base_url
        )
    
    def _get_feature_specific_parameters(self, feature_type: str) -> Dict[str, Any]:
        """Get parameters specific to feature type"""
        base_params = {
            "temperature": 0.7,
            "top_p": 0.9,
            "top_k": 40,
            "repeat_penalty": 1.1
        }
        
        # Feature-specific overrides
        if feature_type == "meditation":
            base_params.update({
                "temperature": 0.8,  # More creative for meditation
                "top_p": 0.95
            })
        elif feature_type == "journal":
            base_params.update({
                "temperature": 0.6,  # More focused for journaling
                "top_p": 0.85
            })
        elif feature_type == "divination":
            base_params.update({
                "temperature": 0.9,  # More mystical for divination
                "top_p": 0.98
            })
        
        return base_params
    
    def _create_fallback_response(self, feature_type: str) -> str:
        """Create a fallback response when Groq is unavailable"""
        fallback_responses = {
            "meditation": "I understand you're seeking meditation guidance. While I'm setting up my advanced AI capabilities, here's a simple breathing exercise: Take a deep breath in for 4 counts, hold for 4, exhale for 4. Repeat this cycle to find your center.",
            "journal": "I'm here to support your spiritual journaling journey. As I prepare my deeper insights, consider writing about what brings you peace today. What small moment made you feel connected to something greater?",
            "divination": "I sense you're seeking spiritual guidance. While I'm aligning with the cosmic energies, remember that your intuition is your greatest guide. What question burns most brightly in your heart right now?",
            "companion": "Hello, spiritual seeker! I'm here to walk this path with you. As I prepare my deeper wisdom, what's on your mind today? I'm listening with an open heart.",
            "wisdom": "I'm here to share spiritual wisdom with you. While I'm gathering the ancient knowledge, what specific guidance are you seeking today? Your question will help me provide the most relevant insights."
        }
        
        return fallback_responses.get(feature_type.lower(), fallback_responses.get("meditation", "I'm here to support your spiritual journey. What guidance do you seek today?"))
    
    async def generate(self, request: LLMRequest) -> AsyncGenerator[LLMResponse, None]:
        """
        Generate response from Groq
        
        Args:
            request: Standardized LLM request
            
        Yields:
            Streaming LLM responses
        """
        try:
            # Check if Groq is running
            if not await self._check_health():
                # Provide fallback response
                fallback_content = self._create_fallback_response(request.feature_type)
                yield LLMResponse(
                    content=fallback_content,
                    is_complete=True,
                    llm_metadata={
                        "provider": self.provider_name,
                        "model": self.model_name,
                        "feature_type": request.feature_type,
                        "fallback": True,
                        "error": "Groq service unavailable"
                    }
                )
                return
            
            # Get feature-specific parameters
            params = self._get_feature_specific_parameters(request.feature_type)
            
            # Override with request parameters if provided
            if request.temperature is not None:
                params["temperature"] = request.temperature
            if request.max_tokens is not None:
                params["max_tokens"] = request.max_tokens
            
            # Prepare Groq request
            groq_request = {
                "model": self.model_name,
                "messages": [{"role": "user", "content": request.prompt}],
                "stream": request.stream,
                "max_tokens": params.get("max_tokens", self.config.max_tokens),
                "temperature": params.get("temperature", 0.7),
                "top_p": params.get("top_p", 0.9)
            }
            
            if request.stream:
                async for response in self._stream_response(groq_request):
                    yield response
            else:
                response = await self._generate_single_response(groq_request)
                yield response
                
        except Exception as e:
            # Error response
            yield LLMResponse(
                content=f"Error generating response: {str(e)}",
                is_complete=True,
                llm_metadata={
                    "provider": self.provider_name,
                    "model": self.model_name,
                    "feature_type": request.feature_type,
                    "error": str(e),
                    "error_type": type(e).__name__
                }
            )
    
    async def _stream_response(self, groq_request: Dict[str, Any]) -> AsyncGenerator[LLMResponse, None]:
        """Stream response from Groq"""
        try:
            # Convert to sync call since Groq doesn't have async streaming yet
            stream = self.client.chat.completions.create(**groq_request)
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield LLMResponse(
                        content=chunk.choices[0].delta.content,
                        is_complete=chunk.choices[0].finish_reason == "stop",
                        llm_metadata={
                            "provider": self.provider_name,
                            "model": self.model_name,
                            "feature_type": groq_request.get("feature_type", "unknown"),
                            "streaming": True,
                            "finish_reason": chunk.choices[0].finish_reason
                        }
                    )
                    
        except Exception as e:
            raise Exception(f"Groq streaming error: {str(e)}")
    
    async def _generate_single_response(self, groq_request: Dict[str, Any]) -> LLMResponse:
        """Generate single complete response from Groq"""
        try:
            # Convert to sync call since Groq doesn't have async yet
            response = self.client.chat.completions.create(**groq_request)
            
            content = response.choices[0].message.content or ""
            
            return LLMResponse(
                content=content,
                is_complete=True,
                llm_metadata={
                    "provider": self.provider_name,
                    "model": self.model_name,
                    "feature_type": groq_request.get("feature_type", "unknown"),
                    "streaming": False,
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    } if response.usage else None
                }
            )
                    
        except Exception as e:
            raise Exception(f"Groq single response error: {str(e)}")
    
    async def health_check(self) -> LLMHealthStatus:
        """Check Groq service health"""
        start_time = time.time()
        logger = logging.getLogger(__name__)
        
        try:
            # Simple health check by making a minimal request
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            
            response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            # Only log in development/staging
            if logger.isEnabledFor(logging.INFO):
                logger.info(f"Groq health check successful - {response_time:.2f}ms")
            
            return LLMHealthStatus(
                healthy=True,
                provider_name=self.provider_name,
                model_name=self.model_name,
                response_time=response_time
            )
                    
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.error(f"Groq health check exception - {type(e).__name__}: {e}")
            return LLMHealthStatus(
                healthy=False,
                provider_name=self.provider_name,
                model_name=self.model_name,
                response_time=response_time,
                error_message=str(e)
            )
    
    async def _check_health(self) -> bool:
        """Quick health check for internal use"""
        try:
            health = await self.health_check()
            return health.healthy
        except Exception:
            return False
    
    async def close(self) -> None:
        """Clean up resources"""
        # Groq client doesn't require explicit cleanup
        pass
