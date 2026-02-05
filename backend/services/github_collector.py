import requests
from typing import Dict, List, Optional
from datetime import datetime
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import get_settings

settings = get_settings()


class GitHubCollector:
    """Collects data from GitHub REST API"""
    
    def __init__(self, token: Optional[str] = None):
        self.token = token or settings.GITHUB_TOKEN
        self.base_url = settings.GITHUB_API_BASE_URL
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self.rate_limit_remaining = 5000
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make authenticated request to GitHub API"""
        url = f"{self.base_url}/{endpoint}"
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            self.rate_limit_remaining = int(response.headers.get('X-RateLimit-Remaining', 5000))
            
            if response.status_code == 403 and self.rate_limit_remaining == 0:
                reset_time = int(response.headers.get('X-RateLimit-Reset', 0))
                wait_time = max(reset_time - time.time(), 0)
                raise Exception(f"Rate limit exceeded. Reset in {wait_time} seconds")
            
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            print(f"Error making request to {endpoint}: {str(e)}")
            return None
    
    def get_user_info(self, username: str) -> Optional[Dict]:
        """Get user profile information"""
        return self._make_request(f"users/{username}")
    
    def get_repositories(self, username: str) -> List[Dict]:
        """Get all public repositories"""
        repos = []
        page = 1
        per_page = 100
        
        while True:
            data = self._make_request(
                f"users/{username}/repos",
                params={"page": page, "per_page": per_page, "type": "owner"}
            )
            
            if not data or len(data) == 0:
                break
            
            repos.extend(data)
            
            if len(data) < per_page:
                break
            
            page += 1
        
        return repos
    
    def get_repository_languages(self, username: str, repo_name: str) -> Dict[str, int]:
        """Get programming languages used"""
        data = self._make_request(f"repos/{username}/{repo_name}/languages")
        return data if data else {}
    
    def get_repository_commits(self, username: str, repo_name: str) -> List[Dict]:
        """Get commit history"""
        commits = []
        page = 1
        per_page = 100
        max_commits = 500
        
        while len(commits) < max_commits:
            data = self._make_request(
                f"repos/{username}/{repo_name}/commits",
                params={"page": page, "per_page": per_page}
            )
            
            if not data or len(data) == 0:
                break
            
            commits.extend(data)
            
            if len(data) < per_page:
                break
            
            page += 1
        
        return commits
    
    def get_repository_contents(self, username: str, repo_name: str, path: str = "") -> List[Dict]:
        """Get repository file structure"""
        data = self._make_request(f"repos/{username}/{repo_name}/contents/{path}")
        return data if isinstance(data, list) else []
    
    def get_repository_readme(self, username: str, repo_name: str) -> bool:
        """Check if repository has README"""
        data = self._make_request(f"repos/{username}/{repo_name}/readme")
        return data is not None
    
    def count_lines_of_code(self, username: str, repo_name: str) -> int:
        """Estimate lines of code"""
        try:
            contents = self.get_repository_contents(username, repo_name)
            total_lines = 0
            
            for item in contents:
                if item.get('type') == 'file':
                    size_bytes = item.get('size', 0)
                    estimated_lines = size_bytes // 40
                    total_lines += estimated_lines
            
            return total_lines
        except:
            return 0
    
    def count_files_and_folders(self, username: str, repo_name: str, path: str = "", 
                                 visited: set = None) -> tuple:
        """Count files and folders"""
        if visited is None:
            visited = set()
        
        file_count = 0
        folder_count = 0
        
        try:
            contents = self.get_repository_contents(username, repo_name, path)
            
            for item in contents:
                item_path = item.get('path', '')
                
                if item_path in visited:
                    continue
                
                visited.add(item_path)
                
                if item.get('type') == 'file':
                    file_count += 1
                elif item.get('type') == 'dir':
                    folder_count += 1
                    if folder_count < 50:
                        sub_files, sub_folders = self.count_files_and_folders(
                            username, repo_name, item_path, visited
                        )
                        file_count += sub_files
                        folder_count += sub_folders
            
            return file_count, folder_count
        
        except:
            return file_count, folder_count
    
    def collect_full_profile_data(self, username: str) -> Dict:
        """Collect all data for GitHub profile"""
        print(f"Collecting data for GitHub user: {username}")
        
        user_info = self.get_user_info(username)
        if not user_info:
            return {"error": "User not found"}
        
        repositories = self.get_repositories(username)
        print(f"Found {len(repositories)} repositories")
        
        detailed_repos = []
        
        for repo in repositories:
            repo_name = repo['name']
            print(f"Analyzing repository: {repo_name}")
            
            repo_data = {
                'name': repo_name,
                'description': repo.get('description', ''),
                'is_fork': repo.get('fork', False),
                'is_private': repo.get('private', False),
                'stars': repo.get('stargazers_count', 0),
                'forks': repo.get('forks_count', 0),
                'size_kb': repo.get('size', 0),
                'created_at': repo.get('created_at'),
                'updated_at': repo.get('updated_at'),
                'default_branch': repo.get('default_branch', 'main'),
            }
            
            languages = self.get_repository_languages(username, repo_name)
            repo_data['languages'] = languages
            repo_data['primary_language'] = repo.get('language')
            
            commits = self.get_repository_commits(username, repo_name)
            repo_data['commits'] = commits
            repo_data['commit_count'] = len(commits)
            
            file_count, folder_count = self.count_files_and_folders(username, repo_name)
            repo_data['file_count'] = file_count
            repo_data['folder_count'] = folder_count
            
            repo_data['has_readme'] = self.get_repository_readme(username, repo_name)
            repo_data['lines_of_code'] = self.count_lines_of_code(username, repo_name)
            
            detailed_repos.append(repo_data)
            time.sleep(0.5)
        
        return {
            'user_info': user_info,
            'repositories': detailed_repos,
            'total_public_repos': user_info.get('public_repos', 0),
            'created_at': user_info.get('created_at'),
            'updated_at': user_info.get('updated_at'),
        }
