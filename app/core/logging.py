"""
Logging Configuration for Soul Sync

Provides structured logging configuration for different environments.
"""

import logging
import sys
from typing import Dict, Any
from app.core.config import settings


def setup_logging():
    """Setup logging configuration based on environment"""
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Clear any existing handlers
    root_logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Set log level based on environment
    if settings.ENVIRONMENT == "production":
        log_level = logging.ERROR
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    elif settings.ENVIRONMENT == "staging":
        log_level = logging.INFO
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    else:  # development
        log_level = logging.INFO
        log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    console_handler.setLevel(log_level)
    
    # Create formatter
    formatter = logging.Formatter(log_format)
    console_handler.setFormatter(formatter)
    
    # Add handler to root logger
    root_logger.addHandler(console_handler)
    
    # Configure specific loggers
    configure_specific_loggers()
    
    return root_logger


def configure_specific_loggers():
    """Configure specific loggers for different components"""
    
    # SQLAlchemy logging - only show SQL in development
    if settings.ENVIRONMENT == "development" and settings.DEBUG and settings.LOG_SQL:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)
        logging.getLogger("sqlalchemy.pool").setLevel(logging.INFO)
    else:
        logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
        logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    
    # Uvicorn access logs - only in development
    if settings.ENVIRONMENT == "development" and settings.LOG_ACCESS:
        logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    else:
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    
    # Uvicorn error logs - always show
    logging.getLogger("uvicorn.error").setLevel(logging.INFO)
    
    # FastAPI logs
    logging.getLogger("fastapi").setLevel(logging.INFO)
    
    # Redis logs
    logging.getLogger("redis").setLevel(logging.WARNING)
    
    # HTTPX logs (if using external HTTP clients)
    logging.getLogger("httpx").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name"""
    return logging.getLogger(name)


# Production-ready logging functions
def log_startup_info(logger: logging.Logger):
    """Log crucial startup information for production monitoring"""
    logger.info("🚀 Starting Soul Sync Backend...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    logger.info(f"Database: {'configured' if settings.DATABASE_URL else 'not configured'}")
    logger.info(f"LLM Provider: {settings.LLM_PROVIDER}")


def log_database_status(logger: logging.Logger, success: bool, error: str = None):
    """Log database initialization status"""
    if success:
        logger.info("✅ Database initialized successfully")
    else:
        logger.error(f"❌ Database initialization failed: {error}")


def log_shutdown_info(logger: logging.Logger):
    """Log shutdown information"""
    logger.info("🛑 Shutting down Soul Sync Backend...")
    logger.info("✅ All connections closed")


# Production-optimized logging functions
def log_production_info(logger: logging.Logger, message: str):
    """Log production information (only in production)"""
    if settings.ENVIRONMENT == "production":
        logger.info(f"📊 PROD: {message}")


def log_production_warning(logger: logging.Logger, message: str):
    """Log production warnings (always shown)"""
    logger.warning(f"⚠️  PROD: {message}")


def log_production_error(logger: logging.Logger, message: str, error: Exception = None):
    """Log production errors (always shown)"""
    if error:
        logger.error(f"❌ PROD: {message} - {type(error).__name__}: {str(error)}")
    else:
        logger.error(f"❌ PROD: {message}")


def log_health_check(logger: logging.Logger, service: str, healthy: bool, response_time: float = None):
    """Log health check results for production monitoring"""
    status = "✅" if healthy else "❌"
    time_info = f" ({response_time:.2f}ms)" if response_time else ""
    logger.info(f"{status} Health Check - {service}: {'healthy' if healthy else 'unhealthy'}{time_info}")
