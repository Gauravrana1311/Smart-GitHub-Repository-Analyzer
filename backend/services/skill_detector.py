from typing import Dict, List
import numpy as np
from collections import defaultdict
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class SkillDetector:
    """Automatically detects skills from repository data"""
    
    def __init__(self):
        self.framework_indicators = {
            'React': ['package.json', 'react', 'jsx', 'tsx'],
            'Angular': ['angular.json', 'ng'],
            'Vue': ['vue.config.js', '.vue'],
            'Node.js': ['package.json', 'node_modules'],
            'Django': ['manage.py', 'settings.py', 'django'],
            'Flask': ['app.py', 'flask'],
            'FastAPI': ['main.py', 'fastapi'],
            'Spring': ['pom.xml', 'spring'],
            'Express': ['express', 'package.json'],
            'TensorFlow': ['tensorflow', '.h5', '.pb'],
            'PyTorch': ['torch', '.pt', '.pth'],
            'Pandas': ['pandas', '.csv'],
            'NumPy': ['numpy'],
            'Docker': ['Dockerfile', 'docker-compose.yml'],
            'Kubernetes': ['k8s', 'kubernetes'],
            'MongoDB': ['mongodb', 'mongoose'],
            'PostgreSQL': ['postgresql', 'psql'],
            'MySQL': ['mysql'],
            'Redis': ['redis'],
            'Git': ['.git', '.gitignore'],
        }
    
    def extract_languages_from_repos(self, repositories: List[Dict]) -> Dict[str, Dict]:
        """Extract programming languages with usage statistics"""
        language_stats = defaultdict(lambda: {
            'file_count': 0,
            'repos_used': 0,
            'total_bytes': 0,
            'repos': []
        })
        
        for repo in repositories:
            repo_name = repo.get('name')
            languages = repo.get('languages', {})
            
            for lang, bytes_count in languages.items():
                language_stats[lang]['total_bytes'] += bytes_count
                language_stats[lang]['repos_used'] += 1
                language_stats[lang]['repos'].append(repo_name)
        
        return dict(language_stats)
    
    def detect_frameworks_and_tools(self, repositories: List[Dict]) -> Dict[str, Dict]:
        """Detect frameworks and tools from repository contents"""
        tool_stats = defaultdict(lambda: {
            'repos_used': 0,
            'repos': []
        })
        
        for repo in repositories:
            repo_name = repo.get('name', '').lower()
            description = repo.get('description', '').lower() if repo.get('description') else ''
            
            for framework, indicators in self.framework_indicators.items():
                matched = any(
                    indicator.lower() in repo_name or 
                    indicator.lower() in description
                    for indicator in indicators
                )
                
                if matched:
                    tool_stats[framework]['repos_used'] += 1
                    tool_stats[framework]['repos'].append(repo.get('name'))
        
        return dict(tool_stats)
    
    def determine_skill_level(self, skill_data: Dict, total_repos: int) -> str:
        """Determine skill level: Beginner, Intermediate, or Advanced"""
        repos_used = skill_data.get('repos_used', 0)
        total_bytes = skill_data.get('total_bytes', 0)
        
        repo_ratio = repos_used / max(total_repos, 1)
        
        if repo_ratio >= 0.5 or total_bytes > 100000:
            return 'Advanced'
        elif repo_ratio >= 0.25 or total_bytes > 20000:
            return 'Intermediate'
        else:
            return 'Beginner'
    
    def calculate_skill_diversity_score(self, all_skills: Dict) -> float:
        """Calculate skill diversity score dynamically"""
        if not all_skills:
            return 0
        
        num_skills = len(all_skills)
        
        advanced_count = sum(1 for skill in all_skills.values() 
                           if skill.get('level') == 'Advanced')
        intermediate_count = sum(1 for skill in all_skills.values() 
                               if skill.get('level') == 'Intermediate')
        
        if num_skills <= 3:
            quantity_score = num_skills * 20
        elif num_skills <= 8:
            quantity_score = 60 + (num_skills - 3) * 5
        else:
            quantity_score = 85 + min((num_skills - 8) * 2, 15)
        
        quality_score = (advanced_count * 10) + (intermediate_count * 5)
        
        diversity_score = (quantity_score * 0.6) + (quality_score * 0.4)
        
        return round(min(diversity_score, 100), 2)
    
    def detect_all_skills(self, repositories: List[Dict]) -> Dict:
        """Automatically detect all skills without manual input"""
        if not repositories:
            return {
                'skills': {},
                'diversity_score': 0,
                'total_skills': 0
            }
        
        total_repos = len(repositories)
        
        languages = self.extract_languages_from_repos(repositories)
        frameworks = self.detect_frameworks_and_tools(repositories)
        
        all_skills = {}
        
        for lang, stats in languages.items():
            level = self.determine_skill_level(stats, total_repos)
            all_skills[lang] = {
                'category': 'Language',
                'level': level,
                'repos_used': stats['repos_used'],
                'usage_bytes': stats['total_bytes'],
                'repos': stats['repos']
            }
        
        for tool, stats in frameworks.items():
            level = self.determine_skill_level(stats, total_repos)
            all_skills[tool] = {
                'category': 'Framework/Tool',
                'level': level,
                'repos_used': stats['repos_used'],
                'repos': stats['repos']
            }
        
        diversity_score = self.calculate_skill_diversity_score(all_skills)
        
        return {
            'skills': all_skills,
            'diversity_score': diversity_score,
            'total_skills': len(all_skills),
            'languages_count': len(languages),
            'frameworks_count': len(frameworks)
        }
