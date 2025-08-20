"""
LLM Provider Configuration

Provider-specific configuration classes using Pydantic for validation.
Each provider has its own configuration with appropriate defaults and validation.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from enum import Enum


class LLMProviderType(str, Enum):
    """Supported LLM providers"""
    OLLAMA = "ollama"
    GROQ = "groq"


class OllamaConfig(BaseModel):
    """Configuration for Ollama provider"""
    base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama API base URL"
    )
    model: str = Field(
        default="llama3.2:latest",
        description="Ollama model name"
    )
    timeout: int = Field(
        default=30,
        ge=1,
        le=300,
        description="Request timeout in seconds"
    )
    max_retries: int = Field(
        default=3,
        ge=0,
        le=10,
        description="Maximum retry attempts"
    )
    
    @validator("base_url")
    def validate_base_url(cls, v):
        if not v.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        return v.rstrip("/")


class GroqConfig(BaseModel):
    """Configuration for Groq provider"""
    api_key: str = Field(
        ...,  # Required field
        description="Groq API key"
    )
    model: str = Field(
        default="llama-3.1-8b-instant",
        description="Groq model name"
    )
    base_url: str = Field(
        default="https://api.groq.com",
        description="Groq API base URL"
    )
    max_tokens: int = Field(
        default=1000,
        ge=1,
        le=8192,
        description="Maximum tokens in response"
    )
    timeout: int = Field(
        default=60,
        ge=1,
        le=300,
        description="Request timeout in seconds"
    )
    
    @validator("api_key")
    def validate_api_key(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError("API key cannot be empty")
        return v.strip()


class LLMConfig(BaseModel):
    """Main LLM configuration that includes all provider configs"""
    provider: LLMProviderType = Field(
        default=LLMProviderType.OLLAMA,
        description="Primary LLM provider to use"
    )
    
    # Provider-specific configurations
    ollama: Optional[OllamaConfig] = None
    groq: Optional[GroqConfig] = None
    
    # Global LLM settings
    cache_ttl: int = Field(
        default=1800,  # 30 minutes
        ge=60,
        le=86400,
        description="LLM response cache TTL in seconds"
    )
    enable_streaming: bool = Field(
        default=True,
        description="Enable streaming responses"
    )
    enable_caching: bool = Field(
        default=True,
        description="Enable response caching"
    )
    
    @validator("provider")
    def validate_provider_config(cls, v, values):
        """Validate provider selection"""
        # We'll validate provider configs later in get_provider_config()
        # This allows for more flexible configuration setup
        return v
    
    def get_provider_config(self) -> BaseModel:
        """Get the configuration for the selected provider"""
        provider_configs = {
            LLMProviderType.OLLAMA: self.ollama,
            LLMProviderType.GROQ: self.groq
        }
        
        config = provider_configs.get(self.provider)
        if not config:
            available = [p.value for p in self.get_available_providers()]
            raise ValueError(
                f"No configuration found for provider '{self.provider}'. "
                f"Available providers with configs: {available}"
            )
        
        return config
    
    def is_provider_enabled(self, provider: LLMProviderType) -> bool:
        """Check if a specific provider is enabled"""
        return self.provider == provider
    
    def get_available_providers(self) -> List[LLMProviderType]:
        """Get list of providers with valid configurations"""
        available = []
        if self.ollama:
            available.append(LLMProviderType.OLLAMA)
        if self.groq:
            available.append(LLMProviderType.GROQ)
        return available
