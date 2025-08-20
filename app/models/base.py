"""
Base Model Declaration for Soul Sync

Single source of truth for SQLAlchemy Base declaration.
All models must import Base from this file.
"""

from sqlalchemy.ext.declarative import declarative_base

# Single Base declaration for all models
Base = declarative_base()
