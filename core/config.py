"""
Configuration Management Module

This module provides centralized configuration management for the Enterprise Support Agent system.
It loads settings from environment variables and provides sensible defaults, with validation at startup.

Validates: Requirements 9.1, 9.2, 9.3, 9.4, 9.5
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class DatabaseConfig:
    """Database configuration settings."""
    db_path: str
    knowledge_base_path: str
    
    def validate(self) -> None:
        """Validate database configuration."""
        # Ensure parent directories exist
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        Path(self.knowledge_base_path).mkdir(parents=True, exist_ok=True)


@dataclass
class ModelConfig:
    """Model configuration settings."""
    model_name: str
    temperature: float
    max_tokens: int
    
    def validate(self) -> None:
        """Validate model configuration."""
        if not self.model_name:
            raise ValueError("Model name cannot be empty")
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError(f"Temperature must be between 0.0 and 2.0, got {self.temperature}")
        if self.max_tokens <= 0:
            raise ValueError(f"Max tokens must be positive, got {self.max_tokens}")


@dataclass
class APIConfig:
    """API configuration settings."""
    groq_api_key: str
    
    def validate(self) -> None:
        """Validate API configuration."""
        if not self.groq_api_key:
            raise ValueError("GROQ_API_KEY is required but not set")


@dataclass
class EnvironmentConfig:
    """Environment-specific configuration."""
    environment: str  # development, testing, production
    log_level: str
    log_dir: str
    
    def validate(self) -> None:
        """Validate environment configuration."""
        valid_environments = {"development", "testing", "production"}
        if self.environment not in valid_environments:
            raise ValueError(f"Environment must be one of {valid_environments}, got {self.environment}")
        
        valid_log_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if self.log_level not in valid_log_levels:
            raise ValueError(f"Log level must be one of {valid_log_levels}, got {self.log_level}")
        
        # Ensure log directory exists
        Path(self.log_dir).mkdir(parents=True, exist_ok=True)


@dataclass
class RAGConfig:
    """RAG system configuration settings."""
    vector_top_k: int
    bm25_top_k: int
    relevance_threshold: float
    dynamic_threshold_margin: float
    verification_temperature: float
    
    def validate(self) -> None:
        """Validate RAG configuration."""
        if self.vector_top_k <= 0:
            raise ValueError(f"Vector top_k must be positive, got {self.vector_top_k}")
        if self.bm25_top_k <= 0:
            raise ValueError(f"BM25 top_k must be positive, got {self.bm25_top_k}")
        if self.relevance_threshold <= 0:
            raise ValueError(f"Relevance threshold must be positive, got {self.relevance_threshold}")
        if self.dynamic_threshold_margin < 0:
            raise ValueError(f"Dynamic threshold margin must be non-negative, got {self.dynamic_threshold_margin}")
        if not 0.0 <= self.verification_temperature <= 2.0:
            raise ValueError(f"Verification temperature must be between 0.0 and 2.0, got {self.verification_temperature}")


class ConfigurationManager:
    """
    Centralized configuration manager for the Enterprise Support Agent system.
    
    This class loads configuration from environment variables and provides sensible defaults.
    It validates all configuration values at startup to ensure system integrity.
    
    Validates: Requirements 9.1, 9.2, 9.3, 9.4, 9.5
    """
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Initialize the configuration manager.
        
        Args:
            env_file: Optional path to .env file. If None, uses default .env in project root.
        """
        # Load environment variables from .env file
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        # Get project root directory
        self.project_root = Path(__file__).parent.parent
        
        # Initialize configuration sections
        self._database_config: Optional[DatabaseConfig] = None
        self._model_config: Optional[ModelConfig] = None
        self._api_config: Optional[APIConfig] = None
        self._environment_config: Optional[EnvironmentConfig] = None
        self._rag_config: Optional[RAGConfig] = None
        
        # Load and validate all configurations
        self._load_configurations()
        self._validate_all()
    
    def _load_configurations(self) -> None:
        """Load all configuration sections from environment variables with defaults."""
        self._database_config = self._load_database_config()
        self._model_config = self._load_model_config()
        self._api_config = self._load_api_config()
        self._environment_config = self._load_environment_config()
        self._rag_config = self._load_rag_config()
    
    def _load_database_config(self) -> DatabaseConfig:
        """Load database configuration with sensible defaults."""
        db_path = os.getenv(
            "DATABASE_PATH",
            str(self.project_root / "data" / "database" / "database.db")
        )
        knowledge_base_path = os.getenv(
            "KNOWLEDGE_BASE_PATH",
            str(self.project_root / "database" / "knowledge_base")
        )
        return DatabaseConfig(
            db_path=db_path,
            knowledge_base_path=knowledge_base_path
        )
    
    def _load_model_config(self) -> ModelConfig:
        """Load model configuration with sensible defaults."""
        model_name = os.getenv("MODEL_NAME", "llama-3.3-70b-versatile")
        temperature = float(os.getenv("MODEL_TEMPERATURE", "0.7"))
        max_tokens = int(os.getenv("MODEL_MAX_TOKENS", "2048"))
        
        return ModelConfig(
            model_name=model_name,
            temperature=temperature,
            max_tokens=max_tokens
        )
    
    def _load_api_config(self) -> APIConfig:
        """Load API configuration."""
        groq_api_key = os.getenv("GROQ_API_KEY", "")
        return APIConfig(groq_api_key=groq_api_key)
    
    def _load_environment_config(self) -> EnvironmentConfig:
        """Load environment-specific configuration with sensible defaults."""
        environment = os.getenv("ENVIRONMENT", "development")
        log_level = os.getenv("LOG_LEVEL", "INFO")
        log_dir = os.getenv("LOG_DIR", str(self.project_root / "logs"))
        
        return EnvironmentConfig(
            environment=environment,
            log_level=log_level,
            log_dir=log_dir
        )
    
    def _load_rag_config(self) -> RAGConfig:
        """Load RAG system configuration with sensible defaults."""
        vector_top_k = int(os.getenv("RAG_VECTOR_TOP_K", "5"))
        bm25_top_k = int(os.getenv("RAG_BM25_TOP_K", "5"))
        relevance_threshold = float(os.getenv("RAG_RELEVANCE_THRESHOLD", "1.0"))
        dynamic_threshold_margin = float(os.getenv("RAG_DYNAMIC_THRESHOLD_MARGIN", "0.2"))
        verification_temperature = float(os.getenv("RAG_VERIFICATION_TEMPERATURE", "0.0"))
        
        return RAGConfig(
            vector_top_k=vector_top_k,
            bm25_top_k=bm25_top_k,
            relevance_threshold=relevance_threshold,
            dynamic_threshold_margin=dynamic_threshold_margin,
            verification_temperature=verification_temperature
        )
    
    def _validate_all(self) -> None:
        """Validate all configuration sections at startup."""
        try:
            self._database_config.validate()
            self._model_config.validate()
            self._api_config.validate()
            self._environment_config.validate()
            self._rag_config.validate()
        except ValueError as e:
            raise ValueError(f"Configuration validation failed: {e}")
    
    @property
    def database(self) -> DatabaseConfig:
        """Get database configuration."""
        return self._database_config
    
    @property
    def model(self) -> ModelConfig:
        """Get model configuration."""
        return self._model_config
    
    @property
    def api(self) -> APIConfig:
        """Get API configuration."""
        return self._api_config
    
    @property
    def environment(self) -> EnvironmentConfig:
        """Get environment configuration."""
        return self._environment_config
    
    @property
    def rag(self) -> RAGConfig:
        """Get RAG configuration."""
        return self._rag_config
    
    def get_config_value(self, key: str, default: Optional[str] = None) -> str:
        """
        Get a configuration value by key.
        
        This method provides a generic way to access configuration values.
        It returns either the configured value, a sensible default, or raises an error.
        
        Args:
            key: Configuration key to retrieve
            default: Default value if key is not found
            
        Returns:
            Configuration value as string
            
        Raises:
            ValueError: If key is not found and no default is provided
            
        Validates: Requirements 9.1, 9.2, 9.3
        """
        value = os.getenv(key, default)
        if value is None:
            raise ValueError(f"Configuration key '{key}' not found and no default provided")
        return value
    
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.environment == "development"
    
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.environment.environment == "testing"
    
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.environment == "production"


# Global configuration instance
_config_instance: Optional[ConfigurationManager] = None


def get_config(env_file: Optional[str] = None) -> ConfigurationManager:
    """
    Get the global configuration instance.
    
    This function implements a singleton pattern to ensure only one configuration
    instance exists throughout the application lifecycle.
    
    Args:
        env_file: Optional path to .env file for initialization
        
    Returns:
        ConfigurationManager instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = ConfigurationManager(env_file)
    return _config_instance


def reset_config() -> None:
    """
    Reset the global configuration instance.
    
    This is primarily useful for testing purposes to ensure a clean state.
    """
    global _config_instance
    _config_instance = None
