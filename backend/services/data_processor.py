from typing import Dict, List
from datetime import datetime
import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class DataProcessor:
    """Cleans and preprocesses GitHub data"""
    
    def __init__(self):
        self.filtered_repos = []
        self.filtered_count = 0
    
    def clean_repository_data(self, repositories: List[Dict]) -> List[Dict]:
        """Filter and clean repository data"""
        cleaned_repos = []
        
        for repo in repositories:
            # Filter criteria
            is_empty = (
                repo.get('commit_count', 0) == 0 or
                repo.get('file_count', 0) == 0 or
                repo.get('size_kb', 0) < 10
            )
            
            # Check for auto-generated repo names
            repo_name = repo.get('name', '').lower()
            is_auto_generated = any(keyword in repo_name for keyword in [
                'untitled', 'new-repo', 'test-repo', 'my-project-', 'repo-'
            ])
            
            # Skip if empty or auto-generated
            if is_empty or is_auto_generated:
                self.filtered_count += 1
                continue
            
            # Normalize timestamps
            for date_field in ['created_at', 'updated_at']:
                if date_field in repo and repo[date_field]:
                    try:
                        repo[date_field] = datetime.fromisoformat(
                            repo[date_field].replace('Z', '+00:00')
                        )
                    except:
                        repo[date_field] = None
            
            # Normalize commit timestamps
            if 'commits' in repo:
                for commit in repo['commits']:
                    if 'commit' in commit and 'author' in commit['commit']:
                        date_str = commit['commit']['author'].get('date')
                        if date_str:
                            try:
                                commit['commit']['author']['date'] = datetime.fromisoformat(
                                    date_str.replace('Z', '+00:00')
                                )
                            except:
                                pass
            
            cleaned_repos.append(repo)
        
        print(f"Filtered out {self.filtered_count} repositories")
        print(f"Kept {len(cleaned_repos)} repositories for analysis")
        
        return cleaned_repos
    
    def extract_commit_timeline(self, repositories: List[Dict]) -> List[Dict]:
        """Extract and aggregate commit timeline data"""
        all_commits = []
        
        for repo in repositories:
            repo_name = repo.get('name')
            commits = repo.get('commits', [])
            
            for commit in commits:
                try:
                    commit_data = commit.get('commit', {})
                    author_data = commit_data.get('author', {})
                    commit_date = author_data.get('date')
                    
                    if commit_date:
                        if isinstance(commit_date, str):
                            commit_date = datetime.fromisoformat(
                                commit_date.replace('Z', '+00:00')
                            )
                        
                        all_commits.append({
                            'repository': repo_name,
                            'date': commit_date,
                            'message': commit_data.get('message', ''),
                            'author': author_data.get('name', ''),
                        })
                except:
                    continue
        
        # Sort by date
        all_commits.sort(key=lambda x: x['date'])
        
        return all_commits
    
    def aggregate_commits_by_day(self, commits: List[Dict]) -> pd.DataFrame:
        """Aggregate commits by day for pattern analysis"""
        if not commits:
            return pd.DataFrame()
        
        df = pd.DataFrame(commits)
        df['date_only'] = pd.to_datetime(df['date']).dt.date
        
        daily_commits = df.groupby('date_only').size().reset_index(name='commit_count')
        daily_commits['date_only'] = pd.to_datetime(daily_commits['date_only'])
        
        return daily_commits
    
    def calculate_account_age(self, created_at: str) -> int:
        """Calculate account age in days"""
        try:
            if isinstance(created_at, str):
                created_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            else:
                created_date = created_at
            
            age = (datetime.now(created_date.tzinfo) - created_date).days
            return max(age, 0)
        except:
            return 0
    
    def process_full_profile(self, raw_data: Dict) -> Dict:
        """Process complete profile data"""
        if 'error' in raw_data:
            return raw_data
        
        # Clean repositories
        cleaned_repos = self.clean_repository_data(raw_data.get('repositories', []))
        
        # Extract commit timeline
        commit_timeline = self.extract_commit_timeline(cleaned_repos)
        
        # Calculate metrics
        total_commits = sum(repo.get('commit_count', 0) for repo in cleaned_repos)
        total_stars = sum(repo.get('stars', 0) for repo in cleaned_repos)
        
        # Calculate account age
        user_info = raw_data.get('user_info', {})
        account_age = self.calculate_account_age(user_info.get('created_at', ''))
        
        return {
            'user_info': user_info,
            'repositories': cleaned_repos,
            'commit_timeline': commit_timeline,
            'total_repositories': len(cleaned_repos),
            'total_commits': total_commits,
            'total_stars': total_stars,
            'account_age_days': account_age,
            'filtered_repos_count': self.filtered_count,
        }
