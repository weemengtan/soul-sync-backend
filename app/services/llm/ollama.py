"""
Ollama LLM Provider

Implements the LLMProvider protocol for local Ollama instances.
Provides streaming and non-streaming responses with feature-specific optimization.
"""

import json
import asyncio
import aiohttp
import logging
from typing import AsyncGenerator, Dict, Any, Optional
from datetime import datetime
import time

from app.services.llm.base import (
    BaseLLMProvider, 
    LLMRequest, 
    LLMResponse, 
    LLMHealthStatus,
    FeatureType
)
from app.core.llm_config import OllamaConfig


class OllamaProvider(BaseLLMProvider):
    """Ollama provider for AI interactions using local Llama models"""
    
    def __init__(self, config: OllamaConfig):
        super().__init__("ollama", config.model)
        self.config = config
        self.api_url = f"{config.base_url}/api"
        self._session: Optional[aiohttp.ClientSession] = None
    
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
        """Create a fallback response when Ollama is unavailable"""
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
        Generate response from Ollama
        
        Args:
            request: Standardized LLM request
            
        Yields:
            Streaming LLM responses
        """
        try:
            # Check if Ollama is running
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
                        "error": "Ollama service unavailable"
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
            
            # Prepare Ollama request - only include supported parameters
            ollama_request = {
                "model": self.model_name,
                "prompt": request.prompt,
                "stream": request.stream
            }
            
            # Add optional parameters that Ollama supports
            if request.temperature is not None:
                ollama_request["temperature"] = request.temperature
            # Note: Ollama doesn't support max_tokens, repeat_penalty, etc.
            
            if request.stream:
                async for response in self._stream_response(ollama_request):
                    yield response
            else:
                response = await self._generate_single_response(ollama_request)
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
    
    async def _stream_response(self, ollama_request: Dict[str, Any]) -> AsyncGenerator[LLMResponse, None]:
        """Stream response from Ollama"""
        # Create a dedicated session for this streaming request to prevent leaks
        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            try:
                async with session.post(
                    f"{self.api_url}/generate",
                    json=ollama_request
                ) as response:
                    response.raise_for_status()
                    
                    async for line in response.content:
                        if line:
                            try:
                                data = json.loads(line.decode().strip())
                                
                                if "response" in data:
                                    yield LLMResponse(
                                        content=data["response"],
                                        is_complete=data.get("done", False),
                                        llm_metadata={
                                            "provider": self.provider_name,
                                            "model": self.model_name,
                                            "feature_type": ollama_request.get("feature_type", "unknown"),
                                            "streaming": True,
                                            "done": data.get("done", False)
                                        }
                                    )
                            except json.JSONDecodeError:
                                continue
                                
            except Exception as e:
                raise Exception(f"Ollama streaming error: {str(e)}")
    
    async def _generate_single_response(self, ollama_request: Dict[str, Any]) -> LLMResponse:
        """Generate single complete response from Ollama"""
        # Create a dedicated session for this request to prevent leaks
        timeout = aiohttp.ClientTimeout(total=self.config.timeout)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            try:
                async with session.post(
                    f"{self.api_url}/generate",
                    json=ollama_request
                ) as response:
                    response.raise_for_status()
                    
                    # For single response, read the entire response as JSON
                    response_data = await response.json()
                    
                    content = response_data.get("response", "")
                    
                    return LLMResponse(
                        content=content,
                        is_complete=True,
                        llm_metadata={
                            "provider": self.provider_name,
                            "model": self.model_name,
                            "feature_type": ollama_request.get("feature_type", "unknown"),
                            "streaming": False
                        }
                    )
                        
            except Exception as e:
                raise Exception(f"Ollama single response error: {str(e)}")
    
    async def health_check(self) -> LLMHealthStatus:
        """Check Ollama service health"""
        start_time = time.time()
        logger = logging.getLogger(__name__)
        
        try:
            # Create a new session specifically for health check to avoid conflicts
            timeout = aiohttp.ClientTimeout(total=5)  # 5 second timeout for health check
            async with aiohttp.ClientSession(timeout=timeout) as session:
                
                async with session.get(f"{self.api_url}/tags") as response:
                    response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                    
                    if response.status == 200:
                        # Only log in development/staging
                        if logger.isEnabledFor(logging.INFO):
                            logger.info(f"Ollama health check successful - {response_time:.2f}ms")
                        
                        return LLMHealthStatus(
                            healthy=True,
                            provider_name=self.provider_name,
                            model_name=self.model_name,
                            response_time=response_time
                        )
                    else:
                        logger.warning(f"Ollama health check failed - HTTP {response.status}")
                        return LLMHealthStatus(
                            healthy=False,
                            provider_name=self.provider_name,
                            model_name=self.model_name,
                            response_time=response_time,
                            error_message=f"HTTP {response.status}"
                        )
                        
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.error(f"Ollama health check exception - {type(e).__name__}: {e}")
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
            return health.healthy  # ✅ Use the correct property name
        except Exception:
            return False
    
    async def close(self) -> None:
        """Clean up resources - no shared sessions to manage"""
        # All sessions are now created per-request and auto-closed
        pass
