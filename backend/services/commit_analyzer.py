from typing import Dict, List
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class CommitAnalyzer:
    """Analyzes commit patterns and consistency"""
    
    def __init__(self):
        pass
    
    def detect_burst_commits(self, daily_commits: pd.DataFrame) -> Dict:
        """Detect burst commit patterns"""
        if daily_commits.empty:
            return {'burst_days': 0, 'max_daily_commits': 0}
        
        burst_threshold = 15
        burst_days = daily_commits[daily_commits['commit_count'] >= burst_threshold]
        
        return {
            'burst_days': len(burst_days),
            'max_daily_commits': int(daily_commits['commit_count'].max()),
            'burst_dates': burst_days['date_only'].tolist() if len(burst_days) > 0 else []
        }
    
    def detect_inactivity_periods(self, daily_commits: pd.DataFrame) -> List[Dict]:
        """Detect long periods of inactivity"""
        if daily_commits.empty or len(daily_commits) < 2:
            return []
        
        daily_commits = daily_commits.sort_values('date_only')
        inactivity_periods = []
        
        for i in range(1, len(daily_commits)):
            prev_date = daily_commits.iloc[i-1]['date_only']
            curr_date = daily_commits.iloc[i]['date_only']
            gap_days = (curr_date - prev_date).days
            
            if gap_days > settings.INACTIVITY_DAYS_THRESHOLD:
                inactivity_periods.append({
                    'start_date': prev_date,
                    'end_date': curr_date,
                    'gap_days': gap_days
                })
        
        return inactivity_periods
    
    def calculate_commit_frequency(self, commits: List[Dict], account_age_days: int) -> Dict:
        """Calculate commit frequency metrics"""
        if not commits or account_age_days == 0:
            return {
                'commits_per_day': 0,
                'commits_per_week': 0,
                'active_days': 0,
                'activity_ratio': 0
            }
        
        df = pd.DataFrame(commits)
        df['date_only'] = pd.to_datetime(df['date']).dt.date
        
        active_days = df['date_only'].nunique()
        total_commits = len(commits)
        
        commits_per_day = total_commits / max(account_age_days, 1)
        commits_per_week = commits_per_day * 7
        activity_ratio = active_days / max(account_age_days, 1)
        
        return {
            'commits_per_day': round(commits_per_day, 2),
            'commits_per_week': round(commits_per_week, 2),
            'active_days': active_days,
            'activity_ratio': round(activity_ratio, 3)
        }
    
    def detect_completed_project_pattern(self, commits: List[Dict], 
                                         repositories: List[Dict]) -> Dict:
        """
        NEW: Detect if developer uploads complete, finished projects
        This is a LEGITIMATE pattern that should be rewarded, not penalized!
        """
        if not commits or not repositories:
            return {
                'is_completed_project_pattern': False,
                'quality_bonus': 0
            }
        
        # Calculate total code volume
        total_loc = sum(repo.get('lines_of_code', 0) for repo in repositories)
        total_files = sum(repo.get('file_count', 0) for repo in repositories)
        total_commits = len(commits)
        
        # Calculate code-to-commit ratio
        loc_per_commit = total_loc / max(total_commits, 1)
        files_per_commit = total_files / max(total_commits, 1)
        
        # Check for completed project indicators
        has_substantial_code = total_loc > 1000  # Significant codebase
        high_code_per_commit = loc_per_commit > 100  # Each commit meaningful
        has_organized_structure = total_files > 10  # Proper organization
        
        # Check if projects have documentation (sign of completion)
        documented_repos = sum(1 for repo in repositories if repo.get('has_readme', False))
        documentation_ratio = documented_repos / max(len(repositories), 1)
        well_documented = documentation_ratio > 0.5
        
        # Determine if this is a completed project pattern
        is_completed_pattern = (
            has_substantial_code and 
            high_code_per_commit and 
            has_organized_structure and
            well_documented
        )
        
        # Calculate quality bonus (0-40 points)
        quality_bonus = 0
        if is_completed_pattern:
            # Base bonus for completed projects
            quality_bonus = 25
            
            # Additional bonuses
            if loc_per_commit > 200:  # Very substantial code per commit
                quality_bonus += 5
            
            if documentation_ratio > 0.8:  # Excellent documentation
                quality_bonus += 5
            
            if total_files > 30:  # Large, well-organized project
                quality_bonus += 5
        
        return {
            'is_completed_project_pattern': is_completed_pattern,
            'quality_bonus': min(quality_bonus, 40),
            'loc_per_commit': round(loc_per_commit, 1),
            'files_per_commit': round(files_per_commit, 1),
            'documentation_ratio': round(documentation_ratio, 2)
        }
    
    def score_commit_consistency(self, commits: List[Dict], account_age_days: int,
                                 repositories: List[Dict] = None) -> float:
        """
        Calculate commit consistency score (0-100)
        NOW WITH COMPLETED PROJECT RECOGNITION!
        """
        if not commits:
            return 0
        
        # Get frequency metrics
        frequency = self.calculate_commit_frequency(commits, account_age_days)
        
        # Create daily commits DataFrame
        df = pd.DataFrame(commits)
        df['date_only'] = pd.to_datetime(df['date']).dt.date
        daily_commits = df.groupby('date_only').size().reset_index(name='commit_count')
        daily_commits['date_only'] = pd.to_datetime(daily_commits['date_only'])
        
        # Detect patterns
        burst_info = self.detect_burst_commits(daily_commits)
        inactivity_periods = self.detect_inactivity_periods(daily_commits)
        
        # NEW: Check for completed project pattern
        completed_project = self.detect_completed_project_pattern(commits, repositories or [])
        
        # Scoring components
        
        # 1. Activity ratio (30 points max, reduced from 40)
        activity_score = min(frequency['activity_ratio'] * 150, 30)
        
        # 2. Regularity (30 points)
        if burst_info['burst_days'] > len(daily_commits) * 0.3:
            regularity_score = 15
        elif frequency['commits_per_week'] > 3 and frequency['commits_per_week'] < 30:
            regularity_score = 30
        elif frequency['commits_per_week'] >= 30:
            regularity_score = 20
        else:
            # Low commit rate - but check if completed project pattern
            if completed_project['is_completed_project_pattern']:
                regularity_score = 25  # BONUS for completed projects!
            else:
                regularity_score = 10
        
        # 3. Continuity (30 points)
        if len(inactivity_periods) == 0:
            continuity_score = 30
        elif len(inactivity_periods) <= 2:
            continuity_score = 20
        elif len(inactivity_periods) <= 5:
            continuity_score = 10
        else:
            continuity_score = 5
        
        # 4. NEW: Completed Project Quality Bonus (0-40 points)
        quality_bonus = completed_project['quality_bonus']
        
        # Calculate total score
        base_score = activity_score + regularity_score + continuity_score
        total_score = base_score + quality_bonus
        
        return round(min(total_score, 100), 2)
    
    def analyze_commits(self, commits: List[Dict], account_age_days: int,
                       repositories: List[Dict] = None) -> Dict:
        """Complete commit pattern analysis"""
        if not commits:
            return {
                'consistency_score': 0,
                'frequency_metrics': {},
                'burst_info': {},
                'inactivity_periods': [],
                'completed_project_info': {}
            }
        
        # Create DataFrame for analysis
        df = pd.DataFrame(commits)
        df['date_only'] = pd.to_datetime(df['date']).dt.date
        daily_commits = df.groupby('date_only').size().reset_index(name='commit_count')
        daily_commits['date_only'] = pd.to_datetime(daily_commits['date_only'])
        
        # Calculate all metrics
        frequency_metrics = self.calculate_commit_frequency(commits, account_age_days)
        burst_info = self.detect_burst_commits(daily_commits)
        inactivity_periods = self.detect_inactivity_periods(daily_commits)
        completed_project_info = self.detect_completed_project_pattern(commits, repositories or [])
        consistency_score = self.score_commit_consistency(commits, account_age_days, repositories)
        
        return {
            'consistency_score': consistency_score,
            'frequency_metrics': frequency_metrics,
            'burst_info': burst_info,
            'inactivity_periods': inactivity_periods,
            'completed_project_info': completed_project_info,  # NEW!
        }
