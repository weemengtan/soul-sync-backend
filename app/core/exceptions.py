"""
Centralized Exceptions for Soul Sync

All custom exceptions should be defined here to ensure consistency and avoid DRY violations.
"""

from typing import Any, Dict, Optional


class SoulSyncException(Exception):
    """Base exception for Soul Sync application"""
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        status_code: int = 500
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.status_code = status_code


class DatabaseException(SoulSyncException):
    """Database-related exceptions"""
    
    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        table: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            details={"operation": operation, "table": table, **(details or {})},
            status_code=500
        )


class ValidationException(SoulSyncException):
    """Data validation exceptions"""
    
    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            details={"field": field, "value": value, **(details or {})},
            status_code=400
        )


class AuthenticationException(SoulSyncException):
    """Authentication and authorization exceptions"""
    
    def __init__(
        self,
        message: str = "Authentication required",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="AUTHENTICATION_ERROR",
            details=details,
            status_code=401
        )


class AuthorizationException(SoulSyncException):
    """Permission and access control exceptions"""
    
    def __init__(
        self,
        message: str = "Insufficient permissions",
        resource: Optional[str] = None,
        action: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="AUTHORIZATION_ERROR",
            details={"resource": resource, "action": action, **(details or {})},
            status_code=403
        )


class NotFoundException(SoulSyncException):
    """Resource not found exceptions"""
    
    def __init__(
        self,
        message: str = "Resource not found",
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="NOT_FOUND",
            details={"resource_type": resource_type, "resource_id": resource_id, **(details or {})},
            status_code=404
        )


class LLMException(SoulSyncException):
    """LLM and AI service exceptions"""
    
    def __init__(
        self,
        message: str,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="LLM_ERROR",
            details={"provider": provider, "model": model, **(details or {})},
            status_code=500
        )


class CacheException(SoulSyncException):
    """Cache-related exceptions"""
    
    def __init__(
        self,
        message: str,
        operation: Optional[str] = None,
        key: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="CACHE_ERROR",
            details={"operation": operation, "key": key, **(details or {})},
            status_code=500
        )


class ConfigurationException(SoulSyncException):
    """Configuration and environment exceptions"""
    
    def __init__(
        self,
        message: str,
        config_key: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            details={"config_key": config_key, **(details or {})},
            status_code=500
        )


class StreamingException(SoulSyncException):
    """Streaming and real-time communication exceptions"""
    
    def __init__(
        self,
        message: str,
        stream_type: Optional[str] = None,
        connection_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            message=message,
            error_code="STREAMING_ERROR",
            details={"stream_type": stream_type, "connection_id": connection_id, **(details or {})},
            status_code=500
        )
