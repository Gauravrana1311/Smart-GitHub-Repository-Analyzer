from typing import Dict, List
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class QualityAnalyzer:
    """Analyzes project quality based on code metrics"""
    
    def __init__(self):
        self.weights = {
            'code_volume': 0.30,
            'organization': 0.25,
            'documentation': 0.25,
            'originality': 0.20,
        }
    
    def score_code_volume(self, lines_of_code: int, file_count: int) -> float:
        """Score based on codebase size"""
        if lines_of_code < settings.MIN_LINES_OF_CODE:
            loc_score = 0
        elif lines_of_code < 500:
            loc_score = 40
        elif lines_of_code < 2000:
            loc_score = 70
        elif lines_of_code < 10000:
            loc_score = 90
        else:
            loc_score = 100
        
        if file_count < settings.MIN_FILES_FOR_QUALITY:
            file_score = 0
        elif file_count < 10:
            file_score = 50
        elif file_count < 30:
            file_score = 75
        else:
            file_score = 100
        
        return (loc_score * 0.7 + file_score * 0.3)
    
    def score_organization(self, folder_count: int, file_count: int) -> float:
        """Score based on project structure"""
        if file_count == 0:
            return 0
        
        if folder_count == 0:
            return 30
        
        folder_ratio = folder_count / max(file_count, 1)
        
        if folder_ratio < 0.1:
            return 40
        elif folder_ratio < 0.3:
            return 70
        elif folder_ratio < 0.6:
            return 90
        else:
            return 85
    
    def score_documentation(self, has_readme: bool, description: str) -> float:
        """Score based on documentation quality"""
        score = 0
        
        if has_readme:
            score += 70
        
        if description and len(description) > 20:
            score += 30
        elif description:
            score += 15
        
        return min(score, 100)
    
    def score_originality(self, is_fork: bool, stars: int, commit_count: int) -> float:
        """Score based on originality indicators"""
        if is_fork:
            if commit_count > 20:
                return 60
            elif commit_count > 5:
                return 40
            else:
                return 20
        
        base_score = 80
        
        if stars > 50:
            base_score += 20
        elif stars > 10:
            base_score += 10
        elif stars > 0:
            base_score += 5
        
        return min(base_score, 100)
    
    def analyze_repository_quality(self, repo: Dict) -> float:
        """Calculate overall quality score for a repository"""
        lines_of_code = repo.get('lines_of_code', 0)
        file_count = repo.get('file_count', 0)
        folder_count = repo.get('folder_count', 0)
        has_readme = repo.get('has_readme', False)
        description = repo.get('description', '')
        is_fork = repo.get('is_fork', False)
        stars = repo.get('stars', 0)
        commit_count = repo.get('commit_count', 0)
        
        code_volume_score = self.score_code_volume(lines_of_code, file_count)
        organization_score = self.score_organization(folder_count, file_count)
        documentation_score = self.score_documentation(has_readme, description)
        originality_score = self.score_originality(is_fork, stars, commit_count)
        
        overall_score = (
            code_volume_score * self.weights['code_volume'] +
            organization_score * self.weights['organization'] +
            documentation_score * self.weights['documentation'] +
            originality_score * self.weights['originality']
        )
        
        return round(overall_score, 2)
    
    def analyze_all_repositories(self, repositories: List[Dict]) -> Dict:
        """Analyze quality for all repositories"""
        if not repositories:
            return {
                'repository_scores': [],
                'average_quality': 0,
                'total_score': 0,
            }
        
        repository_scores = []
        
        for repo in repositories:
            quality_score = self.analyze_repository_quality(repo)
            repository_scores.append({
                'name': repo.get('name'),
                'quality_score': quality_score,
                'lines_of_code': repo.get('lines_of_code', 0),
                'file_count': repo.get('file_count', 0),
                'has_readme': repo.get('has_readme', False),
                'is_fork': repo.get('is_fork', False),
            })
        
        scores = [r['quality_score'] for r in repository_scores]
        average_quality = np.mean(scores) if scores else 0
        total_score = min(average_quality, 100)
        
        return {
            'repository_scores': repository_scores,
            'average_quality': round(average_quality, 2),
            'total_score': round(total_score, 2),
        }
