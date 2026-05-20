# Configuration Management Guide

## Overview

The Enterprise Support Agent uses a centralized configuration management system located in `core/config.py`. This system loads settings from environment variables, provides sensible defaults, and validates all configuration values at startup.

## Configuration Sections

### 1. Database Configuration

Controls database paths and storage locations.

**Environment Variables:**
- `DATABASE_PATH` - Path to SQLite database file
  - Default: `data/database/database.db`
- `KNOWLEDGE_BASE_PATH` - Path to ChromaDB vector store
  - Default: `database/knowledge_base`

**Example:**
```python
from core.config import get_config

config = get_config()
db_path = config.database.db_path
kb_path = config.database.knowledge_base_path
```

### 2. Model Configuration

Controls LLM model settings.

**Environment Variables:**
- `MODEL_NAME` - Name of the LLM model to use
  - Default: `llama-3.3-70b-versatile`
- `MODEL_TEMPERATURE` - Temperature for response generation (0.0-2.0)
  - Default: `0.7`
- `MODEL_MAX_TOKENS` - Maximum tokens in generated responses
  - Default: `2048`

**Example:**
```python
config = get_config()
model_name = config.model.model_name
temperature = config.model.temperature
max_tokens = config.model.max_tokens
```

### 3. API Configuration

Controls API keys and credentials.

**Environment Variables:**
- `GROQ_API_KEY` - API key for Groq LLM service (required)

**Example:**
```python
config = get_config()
api_key = config.api.groq_api_key
```

### 4. Environment Configuration

Controls environment-specific settings.

**Environment Variables:**
- `ENVIRONMENT` - Deployment environment
  - Valid values: `development`, `testing`, `production`
  - Default: `development`
- `LOG_LEVEL` - Logging verbosity level
  - Valid values: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`
  - Default: `INFO`
- `LOG_DIR` - Directory for log files
  - Default: `logs`

**Example:**
```python
config = get_config()
if config.is_production():
    # Production-specific logic
    pass
elif config.is_development():
    # Development-specific logic
    pass
```

### 5. RAG Configuration

Controls Retrieval-Augmented Generation system settings.

**Environment Variables:**
- `RAG_VECTOR_TOP_K` - Number of top results from vector search
  - Default: `5`
- `RAG_BM25_TOP_K` - Number of top results from BM25 search
  - Default: `5`
- `RAG_RELEVANCE_THRESHOLD` - Maximum distance for relevant documents
  - Default: `1.0`
- `RAG_DYNAMIC_THRESHOLD_MARGIN` - Margin added to best distance for filtering
  - Default: `0.2`
- `RAG_VERIFICATION_TEMPERATURE` - Temperature for LLM verification (0.0 for deterministic)
  - Default: `0.0`

**Example:**
```python
config = get_config()
vector_k = config.rag.vector_top_k
threshold = config.rag.relevance_threshold
```

## Usage Examples

### Basic Usage

```python
from core.config import get_config

# Get the global configuration instance
config = get_config()

# Access configuration values
db_path = config.database.db_path
model_name = config.model.model_name
api_key = config.api.groq_api_key
```

### Custom .env File

```python
from core.config import get_config

# Load configuration from a specific .env file
config = get_config(env_file="/path/to/custom/.env")
```

### Generic Configuration Access

```python
from core.config import get_config

config = get_config()

# Get any configuration value with a default
value = config.get_config_value("CUSTOM_KEY", default="default_value")
```

### Environment Checks

```python
from core.config import get_config

config = get_config()

if config.is_production():
    # Enable production features
    enable_monitoring()
    disable_debug_logging()
elif config.is_development():
    # Enable development features
    enable_debug_logging()
    enable_hot_reload()
```

## Configuration Validation

The configuration system validates all settings at startup:

1. **Database paths** - Ensures parent directories exist and are writable
2. **Model settings** - Validates temperature range (0.0-2.0) and positive max_tokens
3. **API keys** - Ensures required keys are present
4. **Environment** - Validates environment is one of: development, testing, production
5. **Log level** - Validates log level is one of: DEBUG, INFO, WARNING, ERROR, CRITICAL
6. **RAG settings** - Validates positive top_k values and valid threshold ranges

If validation fails, the system raises a `ValueError` with a descriptive error message.

## Environment File Setup

Create a `.env` file in the project root:

```env
# Required
GROQ_API_KEY=your_api_key_here

# Optional - Database
DATABASE_PATH=data/database/database.db
KNOWLEDGE_BASE_PATH=database/knowledge_base

# Optional - Model
MODEL_NAME=llama-3.3-70b-versatile
MODEL_TEMPERATURE=0.7
MODEL_MAX_TOKENS=2048

# Optional - Environment
ENVIRONMENT=development
LOG_LEVEL=INFO
LOG_DIR=logs

# Optional - RAG
RAG_VECTOR_TOP_K=5
RAG_BM25_TOP_K=5
RAG_RELEVANCE_THRESHOLD=1.0
RAG_DYNAMIC_THRESHOLD_MARGIN=0.2
RAG_VERIFICATION_TEMPERATURE=0.0
```

## Singleton Pattern

The configuration system uses a singleton pattern to ensure only one configuration instance exists:

```python
from core.config import get_config

# First call creates the instance
config1 = get_config()

# Subsequent calls return the same instance
config2 = get_config()

assert config1 is config2  # True
```

To reset the configuration (useful for testing):

```python
from core.config import reset_config, get_config

reset_config()
config = get_config()  # Creates a fresh instance
```

## Requirements Validation

This configuration system validates the following requirements:

- **Requirement 9.1**: Loads settings from environment variables and configuration files
- **Requirement 9.2**: Provides API keys, database paths, and model names to components
- **Requirement 9.3**: Provides sensible defaults or raises clear errors for missing values
- **Requirement 9.4**: Supports different configurations for development, testing, and production
- **Requirement 9.5**: Validates configuration values at startup

## Best Practices

1. **Never commit .env files** - Add `.env` to `.gitignore`
2. **Use environment-specific files** - Create `.env.development`, `.env.testing`, `.env.production`
3. **Validate early** - Configuration is validated at startup, so errors are caught immediately
4. **Use the singleton** - Always use `get_config()` instead of creating new instances
5. **Document custom variables** - If you add new environment variables, document them in this guide
