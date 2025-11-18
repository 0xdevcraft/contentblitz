# config/settings.py
import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """
    Configuration settings for ContentBlitz
    """
    
    # API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    SERP_API_KEY: str = os.getenv("SERP_API_KEY", "")
    
    # OpenAI Models
    DEFAULT_MODEL: str = os.getenv("DEFAULT_MODEL", "gpt-4-turbo-preview")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    IMAGE_MODEL: str = os.getenv("IMAGE_MODEL", "dall-e-3")
    
    # Server Settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    # Database Settings
    CHROMADB_PATH: str = os.getenv("CHROMADB_PATH", "./chromadb_data")
    MAX_CONVERSATION_HISTORY: int = int(os.getenv("MAX_CONVERSATION_HISTORY", "50"))
    
    # Feature Flags
    ENABLE_IMAGE_GENERATION: bool = os.getenv("ENABLE_IMAGE_GENERATION", "True").lower() == "true"
    ENABLE_RESEARCH_AGENT: bool = os.getenv("ENABLE_RESEARCH_AGENT", "True").lower() == "true"
    ENABLE_SEO_ANALYSIS: bool = os.getenv("ENABLE_SEO_ANALYSIS", "True").lower() == "true"
    
    # Content Settings
    MIN_BLOG_WORD_COUNT: int = 1500
    MAX_BLOG_WORD_COUNT: int = 2500
    LINKEDIN_POST_MAX_LENGTH: int = 3000
    
    # SEO Settings
    IDEAL_KEYWORD_DENSITY_MIN: float = 1.0
    IDEAL_KEYWORD_DENSITY_MAX: float = 3.0
    MIN_READABILITY_SCORE: int = 60
    
    @classmethod
    def validate(cls) -> Dict[str, Any]:
        """
        Validate required settings and return status
        """
        issues = []
        warnings = []
        
        # Check required API keys
        if not cls.OPENAI_API_KEY:
            issues.append("OPENAI_API_KEY is not set")
        
        if not cls.SERP_API_KEY:
            warnings.append("SERP_API_KEY is not set (web search will be limited)")
        
        # Check model availability
        if cls.DEFAULT_MODEL not in ["gpt-4-turbo-preview", "gpt-4", "gpt-3.5-turbo"]:
            warnings.append(f"Unusual model specified: {cls.DEFAULT_MODEL}")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings
        }
    
    @classmethod
    def get_all(cls) -> Dict[str, Any]:
        """
        Get all settings as dictionary
        """
        return {
            "openai_api_key_set": bool(cls.OPENAI_API_KEY),
            "serp_api_key_set": bool(cls.SERP_API_KEY),
            "default_model": cls.DEFAULT_MODEL,
            "embedding_model": cls.EMBEDDING_MODEL,
            "image_model": cls.IMAGE_MODEL,
            "host": cls.HOST,
            "port": cls.PORT,
            "debug": cls.DEBUG,
            "chromadb_path": cls.CHROMADB_PATH,
            "max_conversation_history": cls.MAX_CONVERSATION_HISTORY,
            "enable_image_generation": cls.ENABLE_IMAGE_GENERATION,
            "enable_research_agent": cls.ENABLE_RESEARCH_AGENT,
            "enable_seo_analysis": cls.ENABLE_SEO_ANALYSIS,
            "min_blog_word_count": cls.MIN_BLOG_WORD_COUNT,
            "max_blog_word_count": cls.MAX_BLOG_WORD_COUNT,
            "linkedin_post_max_length": cls.LINKEDIN_POST_MAX_LENGTH
        }


# Create settings instance
settings = Settings()
