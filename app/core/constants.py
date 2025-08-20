"""
Constants for Soul Sync

Centralized constants to avoid magic strings and ensure DRY compliance.
All constants used across the application should be defined here.
"""

# Feature Types (matches frontend AI components)
class FeatureType:
    MEDITATION = "meditation"
    JOURNAL = "journal"
    DIVINATION = "divination"
    WISDOM = "wisdom"
    COMPANION = "companion"
    ASSESSMENT = "assessment"
    
    @classmethod
    def all(cls) -> list[str]:
        return [
            cls.MEDITATION, cls.JOURNAL, cls.DIVINATION,
            cls.WISDOM, cls.COMPANION, cls.ASSESSMENT
        ]

# Elemental Types (from spiritual assessment)
class ElementalType:
    EARTH = "earth"
    WATER = "water"
    AIR = "air"
    FIRE = "fire"
    
    @classmethod
    def all(cls) -> list[str]:
        return [cls.EARTH, cls.WATER, cls.AIR, cls.FIRE]

# Spirit Animals (from personality insights)
class SpiritAnimal:
    WOLF = "wolf"
    OWL = "owl"
    BUTTERFLY = "butterfly"
    TURTLE = "turtle"
    DRAGON = "dragon"
    EAGLE = "eagle"
    
    @classmethod
    def all(cls) -> list[str]:
        return [cls.WOLF, cls.OWL, cls.BUTTERFLY, cls.TURTLE, cls.DRAGON, cls.EAGLE]

# Aura Colors (from personality insights)
class AuraColor:
    INDIGO = "indigo"
    VIOLET = "violet"
    GREEN = "green"
    BLUE = "blue"
    RED = "red"
    ORANGE = "orange"
    YELLOW = "yellow"
    
    @classmethod
    def all(cls) -> list[str]:
        return [cls.INDIGO, cls.VIOLET, cls.GREEN, cls.BLUE, cls.RED, cls.ORANGE, cls.YELLOW]

# LLM Providers
class LLMProvider:
    OLLAMA = "ollama"
    GROQ = "groq"      # Add Groq support
    
    @classmethod
    def all(cls) -> list[str]:
        return [cls.OLLAMA, cls.GROQ]

# Session Types
class SessionType:
    MEDITATION = "meditation"
    JOURNAL = "journal"
    DIVINATION = "divination"
    
    @classmethod
    def all(cls) -> list[str]:
        return [cls.MEDITATION, cls.JOURNAL, cls.DIVINATION]

# Milestone Types
class MilestoneType:
    MEDITATION = "meditation"
    JOURNAL = "journal"
    DIVINATION = "divination"
    SPIRITUAL_GROWTH = "spiritual_growth"
    
    @classmethod
    def all(cls) -> list[str]:
        return [cls.MEDITATION, cls.JOURNAL, cls.DIVINATION, cls.SPIRITUAL_GROWTH]

# Divination Systems
class DivinationSystem:
    TAROT = "tarot"
    ICHING = "iching"
    RUNES = "runes"
    ASTROLOGY = "astrology"
    NUMEROLOGY = "numerology"
    PALMISTRY = "palmistry"
    FACE = "face"
    
    @classmethod
    def all(cls) -> list[str]:
        return [
            cls.TAROT, cls.ICHING, cls.RUNES, cls.ASTROLOGY,
            cls.NUMEROLOGY, cls.PALMISTRY, cls.FACE
        ]

# Database Table Names (for consistency)
class TableNames:
    USERS = "users"
    USER_PROFILES = "user_profiles"
    SPIRITUAL_ASSESSMENTS = "spiritual_assessments"
    AI_INTERACTIONS = "ai_interactions"
    AI_RESPONSES = "ai_responses"
    PROGRESS = "progress"
    MILESTONES = "milestones"
    SESSIONS = "sessions"
    MEDITATION_SESSIONS = "meditation_sessions"
    JOURNAL_ENTRIES = "journal_entries"
    DIVINATION_READINGS = "divination_readings"

# Cache Keys (for consistency)
class CacheKeys:
    LLM_PREFIX = "llm"
    USER_PREFIX = "user"
    PROGRESS_PREFIX = "progress"
    SESSION_PREFIX = "session"

# HTTP Status Messages
class StatusMessages:
    SUCCESS = "Success"
    CREATED = "Created"
    UPDATED = "Updated"
    DELETED = "Deleted"
    NOT_FOUND = "Not Found"
    VALIDATION_ERROR = "Validation Error"
    INTERNAL_ERROR = "Internal Server Error"

# Validation Constants
class ValidationLimits:
    MAX_NAME_LENGTH = 100
    MAX_EMAIL_LENGTH = 255
    MAX_PHONE_LENGTH = 20
    MAX_TITLE_LENGTH = 255
    MAX_DESCRIPTION_LENGTH = 1000
    MAX_CONTENT_LENGTH = 10000
    
    MIN_CONNECTION_LEVEL = 1
    MAX_CONNECTION_LEVEL = 10
    MIN_EMOTIONAL_INTENSITY = 1
    MAX_EMOTIONAL_INTENSITY = 10
    MIN_SATISFACTION_SCORE = 1
    MAX_SATISFACTION_SCORE = 5
