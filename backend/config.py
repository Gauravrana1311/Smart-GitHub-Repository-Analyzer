from pydantic_settings import BaseSettings
from functools import lru_cache
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # GitHub API Configuration
    GITHUB_API_BASE_URL: str = "https://api.github.com"
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    
    # API Rate Limiting
    GITHUB_API_RATE_LIMIT: int = 5000
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./github_analyzer.db"
    
    # Scoring Weights (must sum to 1.0)
    WEIGHT_PROJECT_QUALITY: float = 0.35
    WEIGHT_COMMIT_CONSISTENCY: float = 0.25
    WEIGHT_AUTHENTICITY: float = 0.25
    WEIGHT_SKILL_DIVERSITY: float = 0.15
    
    # Quality Thresholds
    MIN_LINES_OF_CODE: int = 50
    MIN_FILES_FOR_QUALITY: int = 3
    
    # Commit Analysis
    BULK_UPLOAD_THRESHOLD_DAYS: int = 1
    BULK_UPLOAD_MIN_COMMITS: int = 10
    INACTIVITY_DAYS_THRESHOLD: int = 90
    
    # Skill Level Thresholds
    SKILL_BEGINNER_MAX_FILES: int = 5
    SKILL_INTERMEDIATE_MAX_FILES: int = 20
    
    # Hiring Recommendation Thresholds
    STRONG_HIRE_THRESHOLD: float = 75.0
    CONSIDER_THRESHOLD: float = 50.0
    
    # CORS Configuration
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache()
def get_settings():
    """Get cached settings instance"""
    return Settings()
