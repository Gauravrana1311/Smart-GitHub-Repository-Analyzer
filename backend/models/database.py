from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()

Base = declarative_base()

class GitHubAnalysis(Base):
    """Main analysis results storage"""
    __tablename__ = "github_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    
    # Raw Data
    total_repositories = Column(Integer, default=0)
    total_commits = Column(Integer, default=0)
    account_age_days = Column(Integer, default=0)
    
    # Scores
    project_quality_score = Column(Float, default=0.0)
    commit_consistency_score = Column(Float, default=0.0)
    authenticity_score = Column(Float, default=0.0)
    skill_diversity_score = Column(Float, default=0.0)
    overall_score = Column(Float, default=0.0)
    
    # Recommendation
    hiring_recommendation = Column(String, default="Not Recommended")
    strengths = Column(JSON, default=list)
    weaknesses = Column(JSON, default=list)
    
    # Detailed Data
    repositories_data = Column(JSON, default=list)
    skills_data = Column(JSON, default=dict)
    commit_timeline_data = Column(JSON, default=list)
    
    # Metadata
    is_valid_profile = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)


class Repository(Base):
    """Individual repository analysis"""
    __tablename__ = "repositories"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, index=True)
    username = Column(String, index=True)
    
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    is_fork = Column(Boolean, default=False)
    is_private = Column(Boolean, default=False)
    
    # Repository Metrics
    stars = Column(Integer, default=0)
    forks = Column(Integer, default=0)
    size_kb = Column(Integer, default=0)
    
    # Code Metrics
    lines_of_code = Column(Integer, default=0)
    file_count = Column(Integer, default=0)
    folder_count = Column(Integer, default=0)
    has_readme = Column(Boolean, default=False)
    
    # Commit Metrics
    commit_count = Column(Integer, default=0)
    first_commit_date = Column(DateTime, nullable=True)
    last_commit_date = Column(DateTime, nullable=True)
    
    # Languages
    primary_language = Column(String, nullable=True)
    languages_data = Column(JSON, default=dict)
    
    # Quality Score
    quality_score = Column(Float, default=0.0)
    is_original = Column(Boolean, default=True)
    
    created_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, nullable=True)


# Database initialization
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency for database sessions"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
