from typing import Dict, List
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class ScoringEngine:
    """Combines all scores and generates hiring recommendation"""
    
    def __init__(self):
        self.weights = {
            'project_quality': settings.WEIGHT_PROJECT_QUALITY,
            'commit_consistency': settings.WEIGHT_COMMIT_CONSISTENCY,
            'authenticity': settings.WEIGHT_AUTHENTICITY,
            'skill_diversity': settings.WEIGHT_SKILL_DIVERSITY,
        }
    
    def calculate_overall_score(self, component_scores: Dict) -> float:
        """Calculate weighted overall score"""
        overall_score = (
            component_scores.get('project_quality', 0) * self.weights['project_quality'] +
            component_scores.get('commit_consistency', 0) * self.weights['commit_consistency'] +
            component_scores.get('authenticity', 0) * self.weights['authenticity'] +
            component_scores.get('skill_diversity', 0) * self.weights['skill_diversity']
        )
        
        return round(min(overall_score, 100), 2)
    
    def generate_hiring_recommendation(self, overall_score: float) -> str:
        """Generate hiring recommendation based on score"""
        if overall_score >= settings.STRONG_HIRE_THRESHOLD:
            return "Strong Hire"
        elif overall_score >= settings.CONSIDER_THRESHOLD:
            return "Consider"
        else:
            return "Not Recommended"
    
    def identify_strengths(self, component_scores: Dict, skills_data: Dict, 
                          quality_data: Dict, commit_data: Dict) -> List[str]:
        """Identify candidate strengths"""
        strengths = []
        
        if component_scores.get('project_quality', 0) >= 70:
            avg_quality = quality_data.get('average_quality', 0)
            strengths.append(f"High-quality projects (avg score: {avg_quality:.1f}/100)")
        
        if component_scores.get('commit_consistency', 0) >= 70:
            freq = commit_data.get('frequency_metrics', {})
            commits_per_week = freq.get('commits_per_week', 0)
            strengths.append(f"Consistent contributor ({commits_per_week:.1f} commits/week)")
        
        if component_scores.get('authenticity', 0) >= 80:
            strengths.append("Authentic development activity with original work")
        
        if component_scores.get('skill_diversity', 0) >= 70:
            total_skills = skills_data.get('total_skills', 0)
            strengths.append(f"Diverse skill set ({total_skills} technologies)")
        
        skills = skills_data.get('skills', {})
        advanced_skills = [name for name, data in skills.items() 
                          if data.get('level') == 'Advanced']
        if len(advanced_skills) >= 2:
            top_skills = ', '.join(advanced_skills[:3])
            strengths.append(f"Advanced proficiency in {top_skills}")
        
        return strengths[:5]
    
    def identify_weaknesses(self, component_scores: Dict, repositories: List[Dict],
                           commit_data: Dict, authenticity_data: Dict) -> List[str]:
        """Identify candidate weaknesses"""
        weaknesses = []
        
        if component_scores.get('project_quality', 0) < 50:
            weaknesses.append("Projects lack depth and documentation")
        
        if component_scores.get('commit_consistency', 0) < 50:
            inactivity = commit_data.get('inactivity_periods', [])
            if inactivity:
                weaknesses.append(f"Irregular activity with {len(inactivity)} long gaps")
            else:
                weaknesses.append("Low commit frequency and irregular patterns")
        
        if component_scores.get('authenticity', 0) < 60:
            minimal_ratio = authenticity_data.get('minimal_work_analysis', {}).get('minimal_ratio', 0)
            if minimal_ratio > 0.3:
                weaknesses.append("Many repositories show minimal coding effort")
            
            fork_ratio = 1 - authenticity_data.get('originality_analysis', {}).get('originality_ratio', 1)
            if fork_ratio > 0.5:
                weaknesses.append("High percentage of forked repositories")
        
        if component_scores.get('skill_diversity', 0) < 40:
            weaknesses.append("Limited technology stack and skill diversity")
        
        if len(repositories) < 3:
            weaknesses.append("Very few public repositories to evaluate")
        
        return weaknesses[:5]
    
    def generate_complete_evaluation(self, quality_analysis: Dict, commit_analysis: Dict,
                                     authenticity_analysis: Dict, skills_analysis: Dict,
                                     repositories: List[Dict]) -> Dict:
        """Generate complete evaluation with scores and recommendations"""
        
        component_scores = {
            'project_quality': quality_analysis.get('total_score', 0),
            'commit_consistency': commit_analysis.get('consistency_score', 0),
            'authenticity': authenticity_analysis.get('authenticity_score', 0),
            'skill_diversity': skills_analysis.get('diversity_score', 0),
        }
        
        overall_score = self.calculate_overall_score(component_scores)
        recommendation = self.generate_hiring_recommendation(overall_score)
        
        strengths = self.identify_strengths(
            component_scores, skills_analysis, quality_analysis, commit_analysis
        )
        weaknesses = self.identify_weaknesses(
            component_scores, repositories, commit_analysis, authenticity_analysis
        )
        
        return {
            'overall_score': overall_score,
            'component_scores': component_scores,
            'hiring_recommendation': recommendation,
            'strengths': strengths,
            'weaknesses': weaknesses,
            'score_weights': self.weights,
        }
