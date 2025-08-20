"""
Uvicorn Configuration for Soul Sync

Provides production-ready uvicorn configuration with proper logging.
"""

import os
from app.core.config import settings

# Uvicorn configuration
uvicorn_config = {
    "app": "app.main:app",
    "host": "0.0.0.0",
    "port": int(os.getenv("PORT", 8000)),
    "reload": settings.DEBUG,
    "log_level": settings.LOG_LEVEL.lower(),
    "access_log": settings.ENVIRONMENT == "development",
    "use_colors": settings.ENVIRONMENT == "development",
    "workers": 1 if settings.ENVIRONMENT == "development" else int(os.getenv("WORKERS", 4)),
    "worker_class": "uvicorn.workers.UvicornWorker",
    "limit_concurrency": int(os.getenv("LIMIT_CONCURRENCY", 1000)),
    "limit_max_requests": int(os.getenv("LIMIT_MAX_REQUESTS", 1000)),
    "timeout_keep_alive": int(os.getenv("TIMEOUT_KEEP_ALIVE", 5)),
    "timeout_graceful_shutdown": int(os.getenv("TIMEOUT_GRACEFUL_SHUTDOWN", 30)),
}

# Production-specific overrides
if settings.ENVIRONMENT == "production":
    uvicorn_config.update({
        "access_log": False,  # Disable access logs in production
        "use_colors": False,
        "log_config": None,  # Use our custom logging config
    })
