# Soul Sync Backend

AI-Powered Spiritual Wellness Platform Backend

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Docker and Docker Compose
- Ollama (for local LLM development)
- `uv` package manager

### 1. Environment Setup

```bash
# Copy environment template
cp env.example .env

# Edit .env with your configuration
# Set LLM_PROVIDER=ollama for local development
# Set LLM_PROVIDER=groq for production with Groq
```

### 2. Start Infrastructure

```bash
# Start PostgreSQL and Redis
docker-compose up -d

# Verify services are running
docker-compose ps
```

### 3. Install Dependencies

```bash
# Install dependencies using uv
uv sync

# Activate virtual environment
source .venv/bin/activate  # On Unix/macOS
# or
.venv\Scripts\activate     # On Windows
```

### 4. Database Setup

```bash
# Initialize database tables
alembic upgrade head

# Or create tables directly (for development)
python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"
```

### 5. Start Development Server

```bash
# Start FastAPI server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🏗️ Architecture

### Database Schema

The backend uses PostgreSQL with the following core models:

- **Users**: Main user accounts and profiles
- **Spiritual Assessment**: 12-step onboarding responses
- **AI Interactions**: All AI conversations and responses
- **Progress**: Spiritual growth tracking and milestones
- **Sessions**: Meditation, journal, and divination sessions
- **Content**: Detailed session data and AI insights

### AI Integration - New Architecture

The backend now uses a **Strategy Pattern + Registry** architecture for LLM providers:

#### **Core Components**

- **`BaseLLMProvider`**: Abstract base class with common functionality
- **`LLMProvider` Protocol**: Interface that all providers must implement
- **`LLMProviderRegistry`**: Manages provider registration and instantiation
- **`LLMService`**: Main service that delegates to configured provider

#### **Supported Providers**

- **Development**: Ollama with Llama 3.2 locally
- **Production**: Groq with Llama 3.1-8b-instant (cloud)
- **Future**: OpenAI GPT-4, Anthropic Claude 3.5 Sonnet

#### **Key Benefits**

- **Zero Hard-coding**: All configuration from environment variables
- **Easy Switching**: Change `LLM_PROVIDER` to switch between providers
- **Consistent Interface**: All providers implement the same methods
- **Extensible**: Easy to add new providers without code changes
- **Production Ready**: Built-in health checks, error handling, and resource management

### Caching Strategy

- **LLM Responses**: 30-minute TTL with profile-based cache keys
- **User Data**: 1-hour TTL for frequently accessed information
- **Cache Invalidation**: Automatic invalidation when user profiles change

## �� Configuration

### Logging Configuration

The backend now uses structured logging with environment-specific configurations:

#### **Development Environment**

- **SQL Queries**: Hidden by default (can be enabled with `DEBUG=true`)
- **Access Logs**: Enabled for debugging
- **Log Level**: INFO
- **Format**: Human-readable with timestamps

#### **Production Environment**

- **SQL Queries**: Always hidden
- **Access Logs**: Disabled for performance
- **Log Level**: WARNING (only errors and warnings)
- **Format**: Structured JSON for log aggregation

#### **Environment Variables**

```bash
# Logging configuration
LOG_LEVEL=INFO          # DEBUG, INFO, WARNING, ERROR
ENVIRONMENT=development  # development, staging, production
DEBUG=false             # Enable/disable debug features
```

#### **Starting with Custom Logging**

```bash
# Development with verbose logging
ENVIRONMENT=development DEBUG=true uv run uvicorn app.main:app --reload

# Production with minimal logging
ENVIRONMENT=production DEBUG=false uv run uvicorn app.main:app

# Using custom uvicorn config
python -m uvicorn --config uvicorn_config.py
```

### Environment Variables

| Variable          | Description                                 | Default                  |
| ----------------- | ------------------------------------------- | ------------------------ |
| `LLM_PROVIDER`    | LLM provider (ollama/groq/openai/anthropic) | `ollama`                 |
| `OLLAMA_BASE_URL` | Ollama API endpoint                         | `http://localhost:11434` |
| `OLLAMA_MODEL`    | Ollama model name                           | `llama3.2:latest`        |
| `GROQ_API_KEY`    | Groq API key (required for groq)            | `None`                   |
| `GROQ_MODEL`      | Groq model name                             | `llama-3.1-8b-instant`   |
| `DATABASE_URL`    | PostgreSQL async connection                 | Local development URL    |
| `REDIS_URL`       | Redis connection                            | Local development URL    |

### LLM Provider Switching

#### **Development (Local Ollama)**

```bash
# .env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest

# Start Ollama locally
ollama serve
ollama pull llama3.2:latest
```

#### **Production (Groq Cloud)**

```bash
# .env
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
ENVIRONMENT=production
DEBUG=false
```

#### **Future Providers**

```bash
# OpenAI
LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4-turbo-preview

# Anthropic
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your_anthropic_key
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

## 🧪 Testing the New Architecture

### **Run the Test Suite**

```bash
# Test the new LLM architecture
python test_llm.py
```

This will:

- Test service creation with current provider
- Verify health checks work
- Test response generation
- Validate provider switching
- Ensure proper cleanup

### **Manual Testing**

```python
# Test different providers programmatically
from app.services.llm import create_llm_service, get_llm_provider

# Create service with current config
llm_service = create_llm_service()

# Get specific provider
ollama_provider = get_llm_provider("ollama")
groq_provider = get_llm_provider("groq")
```

## 📊 Database Management

### Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Database Reset (Development)

```bash
# Drop and recreate database
docker-compose down -v
docker-compose up -d

# Recreate tables
python -c "from app.core.database import init_db; import asyncio; asyncio.run(init_db())"
```

## 🧪 Development

### Code Quality

```bash
# Format code
black app/
isort app/

# Lint code
flake8 app/
mypy app/

# Run tests
pytest
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run all hooks
pre-commit run --all-files
```

## 🚀 Production Deployment

### Environment Setup

1. Set `ENVIRONMENT=production`
2. Configure production database and Redis URLs
3. Set production LLM provider and API keys
4. Configure CORS for production domains
5. Set secure `SECRET_KEY`

### Docker Deployment

```bash
# Build production image
docker build --build-arg ENVIRONMENT=production -t soul-sync-backend .

# Run with production config
docker run -e LLM_PROVIDER=groq -e GROQ_API_KEY=your_key soul-sync-backend
```

### Cloud Platform Deployment

#### **Railway/Heroku**

```bash
# Set environment variables in dashboard
LLM_PROVIDER=groq
GROQ_API_KEY=your_groq_key
ENVIRONMENT=production
```

#### **AWS/GCP/Azure**

```bash
# Set in environment variables or secrets management
export LLM_PROVIDER=groq
export GROQ_API_KEY=your_key
export ENVIRONMENT=production
```

## 🔄 Migration from Old Architecture

The new architecture is **fully backward compatible**. Your existing code will continue to work without changes.

### **What Changed**

- **Internal Implementation**: Uses Strategy Pattern instead of direct service calls
- **Configuration**: More robust validation and provider-specific configs
- **Error Handling**: Better error messages and fallback strategies
- **Health Monitoring**: Built-in health checks for all providers

### **What Stayed the Same**

- **API Interface**: All existing endpoints work unchanged
- **Response Format**: Same response structure and metadata
- **Feature Types**: Same meditation, journal, divination, etc.
- **User Experience**: No changes for end users

## 🎯 Next Steps

1. **Test the new architecture**: Run `python test_llm.py`
2. **Configure your environment**: Set up `.env` for your target provider
3. **Deploy**: Use the same deployment process as before
4. **Monitor**: Check health endpoints for provider status
5. **Scale**: Add new providers as needed without code changes

## 📚 Additional Resources

- **Architecture Documentation**: See `ARCHITECTURE_CLEANUP_SUMMARY.md`
- **API Documentation**: Available at `/docs` when server is running
- **Health Checks**: Available at `/health` endpoint
- **Provider Status**: Check `/health/llm` for LLM provider health
