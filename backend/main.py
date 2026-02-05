from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Optional
import traceback

from config import get_settings
from models.database import init_db, get_db, GitHubAnalysis, Repository
from services.github_collector import GitHubCollector
from services.data_processor import DataProcessor
from services.quality_analyzer import QualityAnalyzer
from services.commit_analyzer import CommitAnalyzer
from services.authenticity_detector import AuthenticityDetector
from services.skill_detector import SkillDetector
from services.scoring_engine import ScoringEngine
from datetime import datetime

settings = get_settings()

# Initialize FastAPI app
app = FastAPI(
    title="GitHub Repository Analyzer for Hiring",
    description="Objectively evaluate developers based on GitHub activity",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database
@app.on_event("startup")
def startup_event():
    init_db()
    print("Database initialized successfully")


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "status": "running",
        "message": "GitHub Repository Analyzer API",
        "version": "1.0.0"
    }


@app.post("/analyze/{username}")
def analyze_github_profile(username: str, db: Session = Depends(get_db)):
    """
    Main endpoint to analyze a GitHub profile.
    Returns comprehensive evaluation and stores in database.
    """
    try:
        print(f"\n{'='*60}")
        print(f"Starting analysis for GitHub user: {username}")
        print(f"{'='*60}\n")
        
        # Check if already analyzed recently
        existing = db.query(GitHubAnalysis).filter(
            GitHubAnalysis.username == username
        ).first()
        
        # Step 1: Collect GitHub data
        print("Step 1: Collecting GitHub data...")
        collector = GitHubCollector()
        raw_data = collector.collect_full_profile_data(username)
        
        if 'error' in raw_data:
            raise HTTPException(status_code=404, detail=raw_data['error'])
        
        # Step 2: Process and clean data
        print("\nStep 2: Processing and cleaning data...")
        processor = DataProcessor()
        processed_data = processor.process_full_profile(raw_data)
        
        # Step 3: Analyze project quality
        print("\nStep 3: Analyzing project quality...")
        quality_analyzer = QualityAnalyzer()
        quality_analysis = quality_analyzer.analyze_all_repositories(
            processed_data['repositories']
        )
        
        # Step 4: Analyze commit patterns
        print("\nStep 4: Analyzing commit patterns...")
        commit_analyzer = CommitAnalyzer()
        commit_analysis = commit_analyzer.analyze_commits(
        processed_data['commit_timeline'],
        processed_data['account_age_days'],
        processed_data['repositories']  # NEW: Pass repositories for quality check
        )

        
        # Step 5: Detect authenticity
        print("\nStep 5: Detecting authenticity...")
        authenticity_detector = AuthenticityDetector()
        authenticity_analysis = authenticity_detector.analyze_authenticity(
            processed_data['commit_timeline'],
            processed_data['repositories']
        )
        
        # Step 6: Detect skills
        print("\nStep 6: Detecting skills...")
        skill_detector = SkillDetector()
        skills_analysis = skill_detector.detect_all_skills(
            processed_data['repositories']
        )
        
        # Step 7: Generate overall evaluation
        print("\nStep 7: Generating overall evaluation...")
        scoring_engine = ScoringEngine()
        evaluation = scoring_engine.generate_complete_evaluation(
            quality_analysis,
            commit_analysis,
            authenticity_analysis,
            skills_analysis,
            processed_data['repositories']
        )
        
        # Step 8: Store in database
        print("\nStep 8: Storing results in database...")
        
        # Prepare repository data for storage
        repo_summary = [
            {
                'name': repo.get('name'),
                'quality_score': next(
                    (r['quality_score'] for r in quality_analysis['repository_scores'] 
                     if r['name'] == repo.get('name')), 
                    0
                ),
                'stars': repo.get('stars', 0),
                'commits': repo.get('commit_count', 0),
                'lines_of_code': repo.get('lines_of_code', 0),
                'primary_language': repo.get('primary_language'),
                'is_fork': repo.get('is_fork', False),
            }
            for repo in processed_data['repositories']
        ]
        
        # Prepare commit timeline for visualization
        commit_timeline = [
            {
                'date': commit['date'].isoformat(),
                'repository': commit['repository']
            }
            for commit in processed_data['commit_timeline'][:1000]
        ]
        
        # Update or create analysis record
        # Update or create analysis record
        if existing:
            existing.analyzed_at = datetime.utcnow()  # ✅ FIXED
            existing.total_repositories = processed_data['total_repositories']
            existing.total_commits = processed_data['total_commits']
            existing.account_age_days = processed_data['account_age_days']
            existing.project_quality_score = evaluation['component_scores']['project_quality']
            existing.commit_consistency_score = evaluation['component_scores']['commit_consistency']
            existing.authenticity_score = evaluation['component_scores']['authenticity']
            existing.skill_diversity_score = evaluation['component_scores']['skill_diversity']
            existing.overall_score = evaluation['overall_score']
            existing.hiring_recommendation = evaluation['hiring_recommendation']
            existing.strengths = evaluation['strengths']
            existing.weaknesses = evaluation['weaknesses']
            existing.repositories_data = repo_summary
            existing.skills_data = skills_analysis['skills']
            existing.commit_timeline_data = commit_timeline
            analysis_record = existing
        else:
            analysis_record = GitHubAnalysis(
            username=username,
            total_repositories=processed_data['total_repositories'],
            total_commits=processed_data['total_commits'],
            account_age_days=processed_data['account_age_days'],
            project_quality_score=evaluation['component_scores']['project_quality'],
            commit_consistency_score=evaluation['component_scores']['commit_consistency'],
            authenticity_score=evaluation['component_scores']['authenticity'],
            skill_diversity_score=evaluation['component_scores']['skill_diversity'],
            overall_score=evaluation['overall_score'],
            hiring_recommendation=evaluation['hiring_recommendation'],
            strengths=evaluation['strengths'],
            weaknesses=evaluation['weaknesses'],
            repositories_data=repo_summary,
            skills_data=skills_analysis['skills'],
            commit_timeline_data=commit_timeline,
            )
        db.add(analysis_record)

        db.commit()
        db.refresh(analysis_record)

        
        print(f"\n{'='*60}")
        print(f"Analysis complete for {username}")
        print(f"Overall Score: {evaluation['overall_score']}/100")
        print(f"Recommendation: {evaluation['hiring_recommendation']}")
        print(f"{'='*60}\n")
        
        # Return complete results
        return {
            'username': username,
            'analyzed_at': analysis_record.analyzed_at.isoformat(),
            'profile_stats': {
                'total_repositories': processed_data['total_repositories'],
                'total_commits': processed_data['total_commits'],
                'account_age_days': processed_data['account_age_days'],
            },
            'scores': {
                'overall_score': evaluation['overall_score'],
                'component_scores': evaluation['component_scores'],
                'score_weights': evaluation['score_weights'],
            },
            'evaluation': {
                'hiring_recommendation': evaluation['hiring_recommendation'],
                'strengths': evaluation['strengths'],
                'weaknesses': evaluation['weaknesses'],
            },
            'repositories': repo_summary,
            'skills': skills_analysis['skills'],
            'commit_timeline': commit_timeline,
            'detailed_analysis': {
                'quality': quality_analysis,
                'commits': commit_analysis,
                'authenticity': authenticity_analysis,
                'skills': skills_analysis,
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"\nError analyzing profile: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/analysis/{username}")
def get_saved_analysis(username: str, db: Session = Depends(get_db)):
    """Retrieve previously saved analysis"""
    analysis = db.query(GitHubAnalysis).filter(
        GitHubAnalysis.username == username
    ).first()
    
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    return {
        'username': analysis.username,
        'analyzed_at': analysis.analyzed_at.isoformat(),
        'profile_stats': {
            'total_repositories': analysis.total_repositories,
            'total_commits': analysis.total_commits,
            'account_age_days': analysis.account_age_days,
        },
        'scores': {
            'overall_score': analysis.overall_score,
            'component_scores': {
                'project_quality': analysis.project_quality_score,
                'commit_consistency': analysis.commit_consistency_score,
                'authenticity': analysis.authenticity_score,
                'skill_diversity': analysis.skill_diversity_score,
            },
        },
        'evaluation': {
            'hiring_recommendation': analysis.hiring_recommendation,
            'strengths': analysis.strengths,
            'weaknesses': analysis.weaknesses,
        },
        'repositories': analysis.repositories_data,
        'skills': analysis.skills_data,
        'commit_timeline': analysis.commit_timeline_data,
    }


@app.get("/analyses")
def list_all_analyses(db: Session = Depends(get_db)):
    """List all analyzed profiles"""
    analyses = db.query(GitHubAnalysis).order_by(
        GitHubAnalysis.analyzed_at.desc()
    ).all()
    
    return [
        {
            'username': a.username,
            'analyzed_at': a.analyzed_at.isoformat(),
            'overall_score': a.overall_score,
            'hiring_recommendation': a.hiring_recommendation,
        }
        for a in analyses
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
