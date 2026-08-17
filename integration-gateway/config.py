"""
Emergency AI Gateway Configuration Management
Centralized configuration for all gateway services and endpoints
"""

import os
from typing import Dict, Any, List


class Config:
    """Base configuration class with all settings"""
    
    # ========================================================================
    # APPLICATION SETTINGS
    # ========================================================================
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")  # development, staging, production
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # ========================================================================
    # GATEWAY SETTINGS
    # ========================================================================
    GATEWAY_HOST = os.getenv("GATEWAY_HOST", "0.0.0.0")
    GATEWAY_PORT = int(os.getenv("GATEWAY_PORT", 5000))
    GATEWAY_DEBUG = DEBUG
    
    # ========================================================================
    # COMPONENT ENDPOINTS
    # ========================================================================
    ML_BACKEND_URL = os.getenv("ML_BACKEND_URL", "http://localhost:5001")
    USER_DASHBOARD_URL = os.getenv("USER_DASHBOARD_URL", "http://localhost:3000")
    ADMIN_DASHBOARD_URL = os.getenv("ADMIN_DASHBOARD_URL", "http://localhost:3001")
    MOBILE_APP_URL = os.getenv("MOBILE_APP_URL", "http://localhost:3002")
    
    COMPONENT_ENDPOINTS: Dict[str, str] = {
        "ml_backend": ML_BACKEND_URL,
        "user_dashboard": USER_DASHBOARD_URL,
        "admin_dashboard": ADMIN_DASHBOARD_URL,
        "mobile_app": MOBILE_APP_URL
    }
    
    COMPONENT_HEALTH_ENDPOINTS: Dict[str, str] = {
        "ml_backend": f"{ML_BACKEND_URL}/health",
        "user_dashboard": USER_DASHBOARD_URL,
        "admin_dashboard": ADMIN_DASHBOARD_URL,
        "mobile_app": MOBILE_APP_URL
    }
    
    # ========================================================================
    # CORS SETTINGS
    # ========================================================================
    ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()]
    CORS_ORIGINS = "*" if "*" in ALLOWED_ORIGINS else ALLOWED_ORIGINS
    
    # ========================================================================
    # RETRY & TIMEOUT SETTINGS
    # ========================================================================
    RETRY_CONFIG: Dict[str, Any] = {
        "default_retries": int(os.getenv("RETRY_ATTEMPTS", 3)),
        "backoff_factor": float(os.getenv("RETRY_BACKOFF", 0.25)),
    }
    
    TIMEOUT_CONFIG: Dict[str, int] = {
        "text_classification": int(os.getenv("TIMEOUT_TEXT", 6)),
        "voice_classification": int(os.getenv("TIMEOUT_VOICE", 15)),
        "image_analysis": int(os.getenv("TIMEOUT_IMAGE", 20)),
        "deduplication": int(os.getenv("TIMEOUT_DEDUP", 4)),
        "health_check": int(os.getenv("TIMEOUT_HEALTH", 1)),
    }
    
    # ========================================================================
    # GOOGLE GEMINI API SETTINGS
    # ========================================================================
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"
    
    GEMINI_CONFIG: Dict[str, Any] = {
        "api_key": GEMINI_API_KEY,
        "model": GEMINI_MODEL,
        "api_url": GEMINI_API_URL,
        "temperature": float(os.getenv("GEMINI_TEMPERATURE", 0.3)),
        "max_tokens": int(os.getenv("GEMINI_MAX_TOKENS", 1024)),
        "timeout": int(os.getenv("GEMINI_TIMEOUT", 30)),
    }
    
    # ========================================================================
    # ML MODEL SETTINGS
    # ========================================================================
    ML_CONFIDENCE_THRESHOLD = float(os.getenv("ML_CONFIDENCE_THRESHOLD", 0.5))
    ML_SEVERITY_WEIGHTS: Dict[str, float] = {
        "FIRE": 95,
        "MEDICAL": 90,
        "ACCIDENT": 85,
        "CRIME": 80,
        "DISTRESS": 75,
        "POLICE": 70,
        "UNKNOWN": 50
    }
    
    # ========================================================================
    # INCIDENT SETTINGS
    # ========================================================================
    INCIDENT_STATUSES = ["PENDING", "IN_PROGRESS", "RESOLVED", "CANCELLED"]
    INCIDENT_TYPES = [
        "MEDICAL", "FIRE", "ACCIDENT", "CRIME", "POLICE",
        "DISTRESS", "TRAFFIC", "RESCUE", "OTHER"
    ]
    
    RESPONDER_TYPES: Dict[str, List[str]] = {
        "ambulance": ["MEDICAL", "ACCIDENT"],
        "fire": ["FIRE"],
        "police": ["POLICE", "CRIME", "DISTRESS"]
    }
    
    # ========================================================================
    # LANGUAGE SETTINGS
    # ========================================================================
    SUPPORTED_LANGUAGES = ["english", "tamil", "tanglish"]
    DEFAULT_LANGUAGE = "english"
    
    # ========================================================================
    # API VERSIONING
    # ========================================================================
    API_VERSION = "1.0.0"
    API_PREFIX = "/api"
    
    # ========================================================================
    # VALIDATION SETTINGS
    # ========================================================================
    MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", 5000))
    MAX_DESCRIPTION_LENGTH = int(os.getenv("MAX_DESCRIPTION_LENGTH", 10000))
    MAX_PHONE_LENGTH = int(os.getenv("MAX_PHONE_LENGTH", 20))
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical configuration settings"""
        errors: List[str] = []
        
        # Check required endpoints
        for name, url in cls.COMPONENT_ENDPOINTS.items():
            if not url:
                errors.append(f"Missing endpoint: {name}")
        
        # Check timeout values are positive
        for name, timeout in cls.TIMEOUT_CONFIG.items():
            if timeout <= 0:
                errors.append(f"Invalid timeout for {name}: {timeout}")
        
        # Check retry config
        if cls.RETRY_CONFIG["default_retries"] < 1:
            errors.append("Retry attempts must be >= 1")
        
        if errors:
            print("Configuration Validation Errors:")
            for error in errors:
                print(f"  ❌ {error}")
            return False
        
        print("✓ Configuration validation passed")
        return True
    
    @classmethod
    def get_summary(cls) -> str:
        """Get human-readable configuration summary"""
        return f"""
╔══════════════════════════════════════════════════╗
║      Emergency AI Gateway Configuration          ║
╢══════════════════════════════════════════════════╣
║ Environment:        {cls.ENVIRONMENT:<25}║
║ Debug Mode:         {str(cls.DEBUG):<25}║
║ Gateway:            {cls.GATEWAY_HOST}:{cls.GATEWAY_PORT:<20}║
║ Log Level:          {cls.LOG_LEVEL:<25}║
╠══════════════════════════════════════════════════╣
║ ML Backend:         {cls.ML_BACKEND_URL:<25}║
║ User Dashboard:     {cls.USER_DASHBOARD_URL:<25}║
║ Admin Dashboard:    {cls.ADMIN_DASHBOARD_URL:<25}║
║ Mobile App:         {cls.MOBILE_APP_URL:<25}║
╠══════════════════════════════════════════════════╣
║ Retry Attempts:     {cls.RETRY_CONFIG['default_retries']:<25}║
║ Backoff Factor:     {cls.RETRY_CONFIG['backoff_factor']:<25}║
║ Languages:          {", ".join(cls.SUPPORTED_LANGUAGES):<22}║
╚══════════════════════════════════════════════════╝
        """


class DevelopmentConfig(Config):
    """Development environment configuration"""
    ENVIRONMENT = "development"
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    """Production environment configuration"""
    ENVIRONMENT = "production"
    DEBUG = False
    LOG_LEVEL = "WARNING"
    
    # Stricter settings for production
    MAX_TEXT_LENGTH = 2000
    ML_CONFIDENCE_THRESHOLD = 0.7


class StagingConfig(Config):
    """Staging environment configuration"""
    ENVIRONMENT = "staging"
    DEBUG = False
    LOG_LEVEL = "INFO"


def get_config() -> Config:
    """Get configuration based on ENVIRONMENT variable"""
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    config_map = {
        "development": DevelopmentConfig,
        "staging": StagingConfig,
        "production": ProductionConfig
    }
    
    config_class = config_map.get(env, DevelopmentConfig)
    return config_class()


if __name__ == "__main__":
    config = get_config()
    print(config.get_summary())
    config.validate()
