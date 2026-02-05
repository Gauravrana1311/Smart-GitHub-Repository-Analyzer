from typing import Dict, List
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class AuthenticityDetector:
    """Detects authenticity of GitHub profile activity"""
    
    def __init__(self):
        pass
    
    def detect_bulk_upload(self, commits: List[Dict], repositories: List[Dict]) -> Dict:
        """Detect bulk upload scenarios with fair logic"""
        if not commits:
            return {'is_bulk_upload': False, 'bulk_upload_score': 100}
        
        df = pd.DataFrame(commits)
        df['date_only'] = pd.to_datetime(df['date']).dt.date
        daily_commits = df.groupby('date_only').size().reset_index(name='commit_count')
        
        bulk_days = daily_commits[
            daily_commits['commit_count'] >= settings.BULK_UPLOAD_MIN_COMMITS
        ]
        
        if len(bulk_days) == 0:
            return {'is_bulk_upload': False, 'bulk_upload_score': 100}
        
        total_loc = sum(repo.get('lines_of_code', 0) for repo in repositories)
        total_commits = len(commits)
        
        avg_loc_per_commit = total_loc / max(total_commits, 1)
        
        if avg_loc_per_commit > 50:
            bulk_upload_score = 90
            is_suspicious = False
        elif avg_loc_per_commit > 20:
            bulk_upload_score = 75
            is_suspicious = False
        else:
            bulk_upload_score = 50
            is_suspicious = True
        
        return {
            'is_bulk_upload': len(bulk_days) > 0,
            'bulk_days_count': len(bulk_days),
            'is_suspicious': is_suspicious,
            'avg_loc_per_commit': round(avg_loc_per_commit, 2),
            'bulk_upload_score': bulk_upload_score
        }
    
    def check_repository_originality(self, repositories: List[Dict]) -> Dict:
        """Check percentage of original vs forked repos"""
        if not repositories:
            return {'originality_ratio': 0, 'original_repos': 0, 'forked_repos': 0}
        
        original_repos = sum(1 for repo in repositories if not repo.get('is_fork', False))
        forked_repos = len(repositories) - original_repos
        
        originality_ratio = original_repos / len(repositories)
        
        return {
            'originality_ratio': round(originality_ratio, 3),
            'original_repos': original_repos,
            'forked_repos': forked_repos
        }
    
    def detect_minimal_modifications(self, repositories: List[Dict]) -> Dict:
        """Detect repositories with minimal actual coding work"""
        minimal_work_repos = []
        
        for repo in repositories:
            loc = repo.get('lines_of_code', 0)
            commits = repo.get('commit_count', 0)
            files = repo.get('file_count', 0)
            
            is_minimal = (
                (loc < settings.MIN_LINES_OF_CODE and commits > 5) or
                (files < settings.MIN_FILES_FOR_QUALITY and commits > 10) or
                (commits > 50 and loc < 200)
            )
            
            if is_minimal:
                minimal_work_repos.append(repo.get('name'))
        
        minimal_ratio = len(minimal_work_repos) / max(len(repositories), 1)
        
        return {
            'minimal_work_repos': minimal_work_repos,
            'minimal_work_count': len(minimal_work_repos),
            'minimal_ratio': round(minimal_ratio, 3)
        }
    
    def calculate_authenticity_score(self, commits: List[Dict], repositories: List[Dict]) -> float:
        """Calculate overall authenticity score (0-100)"""
        if not repositories:
            return 0
        
        bulk_analysis = self.detect_bulk_upload(commits, repositories)
        bulk_score = (bulk_analysis['bulk_upload_score'] / 100) * 30
        
        originality_analysis = self.check_repository_originality(repositories)
        originality_score = originality_analysis['originality_ratio'] * 35
        
        minimal_analysis = self.detect_minimal_modifications(repositories)
        meaningful_ratio = 1 - minimal_analysis['minimal_ratio']
        meaningful_score = meaningful_ratio * 35
        
        total_score = bulk_score + originality_score + meaningful_score
        
        return round(min(total_score, 100), 2)
    
    def analyze_authenticity(self, commits: List[Dict], repositories: List[Dict]) -> Dict:
        """Complete authenticity analysis"""
        bulk_analysis = self.detect_bulk_upload(commits, repositories)
        originality_analysis = self.check_repository_originality(repositories)
        minimal_analysis = self.detect_minimal_modifications(repositories)
        authenticity_score = self.calculate_authenticity_score(commits, repositories)
        
        is_genuine = authenticity_score >= 60
        
        return {
            'authenticity_score': authenticity_score,
            'is_genuine': is_genuine,
            'bulk_upload_analysis': bulk_analysis,
            'originality_analysis': originality_analysis,
            'minimal_work_analysis': minimal_analysis,
        }
