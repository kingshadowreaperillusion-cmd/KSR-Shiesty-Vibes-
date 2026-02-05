"""
GitHub Service for KSR Shiesty Vibes IDE
Handles pushing and pulling projects to/from GitHub repositories
"""

import httpx
import base64
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

GITHUB_API_BASE = "https://api.github.com"


class GitHubService:
    """Service class for GitHub API operations"""
    
    def __init__(self, token: str):
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
    
    def _parse_repo_url(self, repo_url: str) -> Tuple[str, str]:
        """Extract owner and repo name from GitHub URL"""
        # Handle various URL formats
        repo_url = repo_url.rstrip('/')
        if repo_url.endswith('.git'):
            repo_url = repo_url[:-4]
        
        parts = repo_url.split('/')
        if len(parts) >= 2:
            return parts[-2], parts[-1]
        raise ValueError("Invalid GitHub repository URL")
    
    async def verify_token(self) -> Dict:
        """Verify that the GitHub token is valid and return user info"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/user",
                headers=self.headers
            )
            if response.status_code == 200:
                return response.json()
            return None
    
    async def get_user_repos(self, per_page: int = 100, page: int = 1, sort: str = "updated") -> List[Dict]:
        """Get all repositories for the authenticated user"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/user/repos",
                headers=self.headers,
                params={
                    "per_page": per_page,
                    "page": page,
                    "sort": sort,
                    "direction": "desc",
                    "affiliation": "owner,collaborator"
                }
            )
            if response.status_code == 200:
                repos = response.json()
                # Format repos for frontend
                return [
                    {
                        "id": repo["id"],
                        "name": repo["name"],
                        "full_name": repo["full_name"],
                        "description": repo.get("description"),
                        "html_url": repo["html_url"],
                        "clone_url": repo["clone_url"],
                        "language": repo.get("language"),
                        "private": repo["private"],
                        "default_branch": repo.get("default_branch", "main"),
                        "updated_at": repo.get("updated_at"),
                        "stargazers_count": repo.get("stargazers_count", 0),
                        "forks_count": repo.get("forks_count", 0),
                        "size": repo.get("size", 0)
                    }
                    for repo in repos
                ]
            logger.error(f"Failed to get repos: {response.text}")
            return []
    
    async def get_repo_contents(self, owner: str, repo: str, path: str = "", branch: str = None) -> List[Dict]:
        """Get contents of a repository directory"""
        params = {}
        if branch:
            params["ref"] = branch
            
        async with httpx.AsyncClient() as client:
            url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}"
            response = await client.get(url, headers=self.headers, params=params)
            
            if response.status_code == 200:
                return response.json()
            logger.error(f"Failed to get contents: {response.text}")
            return []
    
    async def get_file_content(self, owner: str, repo: str, path: str, branch: str = None) -> Optional[str]:
        """Get content of a single file"""
        params = {}
        if branch:
            params["ref"] = branch
            
        async with httpx.AsyncClient() as client:
            url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}"
            response = await client.get(url, headers=self.headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("encoding") == "base64":
                    import base64
                    return base64.b64decode(data["content"]).decode("utf-8")
                return data.get("content")
            return None
    
    async def import_repo_as_project(self, owner: str, repo: str, branch: str = None) -> Dict:
        """
        Import a GitHub repository as a project.
        Returns project structure with files.
        """
        repo_info = await self.get_repo_info(owner, repo)
        if not repo_info:
            return {"success": False, "error": f"Repository {owner}/{repo} not found"}
        
        if not branch:
            branch = repo_info.get("default_branch", "main")
        
        # Get all files from the repo
        files = []
        contents = await self.get_repo_contents(owner, repo, "", branch)
        
        # Process contents recursively (up to 50 files for now)
        processed = 0
        max_files = 50
        
        async def process_item(item, base_path=""):
            nonlocal processed
            if processed >= max_files:
                return
            
            if item["type"] == "file":
                # Skip binary files and large files
                if item.get("size", 0) > 100000:  # 100KB limit
                    return
                if any(item["name"].endswith(ext) for ext in [".png", ".jpg", ".gif", ".ico", ".woff", ".ttf", ".pdf", ".zip"]):
                    return
                
                content = await self.get_file_content(owner, repo, item["path"], branch)
                if content:
                    files.append({
                        "name": item["name"],
                        "path": item["path"],
                        "content": content
                    })
                    processed += 1
            elif item["type"] == "dir" and processed < max_files:
                # Get directory contents
                dir_contents = await self.get_repo_contents(owner, repo, item["path"], branch)
                for sub_item in dir_contents:
                    await process_item(sub_item, item["path"])
        
        if isinstance(contents, list):
            for item in contents:
                await process_item(item)
        
        # Detect language
        language = repo_info.get("language", "javascript")
        language_map = {
            "JavaScript": "javascript",
            "TypeScript": "javascript",
            "Python": "python",
            "HTML": "html",
            "Java": "java",
            "C++": "cpp",
            "Go": "go",
            "Rust": "rust",
            "Ruby": "ruby",
            "PHP": "php"
        }
        language = language_map.get(language, "javascript").lower()
        
        return {
            "success": True,
            "project": {
                "name": repo_info["name"],
                "description": repo_info.get("description", ""),
                "language": language,
                "github_url": repo_info["html_url"],
                "github_repo": f"{owner}/{repo}",
                "default_branch": branch,
                "files": files
            },
            "file_count": len(files),
            "truncated": processed >= max_files
        }

    async def get_repo_info(self, owner: str, repo: str) -> Optional[Dict]:
        """Get repository information"""
        """Get repository information"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}",
                headers=self.headers
            )
            if response.status_code == 200:
                return response.json()
            return None
    
    async def get_default_branch(self, owner: str, repo: str) -> str:
        """Get the default branch of a repository"""
        repo_info = await self.get_repo_info(owner, repo)
        if repo_info:
            return repo_info.get('default_branch', 'main')
        return 'main'
    
    async def get_branch_sha(self, owner: str, repo: str, branch: str) -> Optional[str]:
        """Get the latest commit SHA for a branch"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/refs/heads/{branch}",
                headers=self.headers
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('object', {}).get('sha')
            return None
    
    async def get_tree(self, owner: str, repo: str, sha: str) -> Optional[Dict]:
        """Get the tree for a specific commit"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees/{sha}",
                headers=self.headers,
                params={"recursive": "1"}
            )
            if response.status_code == 200:
                return response.json()
            return None
    
    async def create_blob(self, owner: str, repo: str, content: str) -> Optional[str]:
        """Create a blob for file content"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/blobs",
                headers=self.headers,
                json={
                    "content": content,
                    "encoding": "utf-8"
                }
            )
            if response.status_code == 201:
                return response.json().get('sha')
            logger.error(f"Failed to create blob: {response.text}")
            return None
    
    async def create_tree(self, owner: str, repo: str, base_tree: str, files: List[Dict]) -> Optional[str]:
        """Create a new tree with the given files"""
        tree_items = []
        
        for file in files:
            blob_sha = await self.create_blob(owner, repo, file['content'])
            if blob_sha:
                tree_items.append({
                    "path": file['path'],
                    "mode": "100644",  # File mode
                    "type": "blob",
                    "sha": blob_sha
                })
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees",
                headers=self.headers,
                json={
                    "base_tree": base_tree,
                    "tree": tree_items
                }
            )
            if response.status_code == 201:
                return response.json().get('sha')
            logger.error(f"Failed to create tree: {response.text}")
            return None
    
    async def create_commit(self, owner: str, repo: str, message: str, tree_sha: str, parent_sha: str) -> Optional[str]:
        """Create a new commit"""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/commits",
                headers=self.headers,
                json={
                    "message": message,
                    "tree": tree_sha,
                    "parents": [parent_sha]
                }
            )
            if response.status_code == 201:
                return response.json().get('sha')
            logger.error(f"Failed to create commit: {response.text}")
            return None
    
    async def update_ref(self, owner: str, repo: str, branch: str, commit_sha: str) -> bool:
        """Update the branch reference to point to the new commit"""
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/refs/heads/{branch}",
                headers=self.headers,
                json={
                    "sha": commit_sha,
                    "force": False
                }
            )
            return response.status_code == 200
    
    async def push_project(
        self, 
        repo_url: str, 
        project_name: str,
        project_description: str,
        project_language: str,
        files: List[Dict],
        commit_message: str = "Update from KSR Shiesty Vibes IDE"
    ) -> Dict:
        """
        Push a project to GitHub
        
        Args:
            repo_url: GitHub repository URL
            project_name: Name of the project
            project_description: Project description
            project_language: Programming language
            files: List of files with 'name' and 'content'
            commit_message: Commit message
            
        Returns:
            Dict with success status, message, and commit SHA
        """
        try:
            owner, repo = self._parse_repo_url(repo_url)
            
            # Verify token
            if not await self.verify_token():
                return {
                    "success": False,
                    "message": "Invalid GitHub token. Please check your Personal Access Token.",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            # Check if repo exists
            repo_info = await self.get_repo_info(owner, repo)
            if not repo_info:
                return {
                    "success": False,
                    "message": f"Repository {owner}/{repo} not found. Please create it on GitHub first.",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            # Get default branch and latest commit
            default_branch = await self.get_default_branch(owner, repo)
            branch_sha = await self.get_branch_sha(owner, repo, default_branch)
            
            if not branch_sha:
                return {
                    "success": False,
                    "message": f"Could not find branch '{default_branch}'. Please initialize the repository with a README.",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            # Prepare files for commit
            files_to_push = []
            synced_file_names = []
            
            # Add project files
            for file in files:
                files_to_push.append({
                    "path": file.get('name', 'untitled'),
                    "content": file.get('content', '')
                })
                synced_file_names.append(file.get('name', 'untitled'))
            
            # Add auto-generated README
            readme_content = f"""# {project_name}

{project_description or 'Project created with KSR Shiesty Vibes IDE'}

## Project Info

- **Language:** {project_language}
- **IDE:** KSR Shiesty Vibes IDE
- **Last synced:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}

---
*Synced using KSR Shiesty Vibes IDE - Your Elite AI Coding Environment* 🚀
"""
            files_to_push.append({
                "path": "README.md",
                "content": readme_content
            })
            synced_file_names.append("README.md")
            
            # Get the base tree
            tree_data = await self.get_tree(owner, repo, branch_sha)
            if not tree_data:
                return {
                    "success": False,
                    "message": "Could not fetch repository tree",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            base_tree_sha = tree_data.get('sha')
            
            # Create new tree with files
            new_tree_sha = await self.create_tree(owner, repo, base_tree_sha, files_to_push)
            if not new_tree_sha:
                return {
                    "success": False,
                    "message": "Failed to create file tree. Check your token has 'repo' permissions.",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            # Create commit
            commit_sha = await self.create_commit(owner, repo, commit_message, new_tree_sha, branch_sha)
            if not commit_sha:
                return {
                    "success": False,
                    "message": "Failed to create commit",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            # Update branch reference
            if not await self.update_ref(owner, repo, default_branch, commit_sha):
                return {
                    "success": False,
                    "message": "Failed to update branch. The repository may have been updated by someone else.",
                    "commit_sha": None,
                    "synced_files": []
                }
            
            return {
                "success": True,
                "message": f"Successfully pushed {len(files_to_push)} files to {owner}/{repo}",
                "commit_sha": commit_sha,
                "synced_files": synced_file_names
            }
            
        except ValueError as e:
            return {
                "success": False,
                "message": str(e),
                "commit_sha": None,
                "synced_files": []
            }
        except Exception as e:
            logger.exception("GitHub push error")
            return {
                "success": False,
                "message": f"GitHub sync failed: {str(e)}",
                "commit_sha": None,
                "synced_files": []
            }
    
    async def get_file_content(self, owner: str, repo: str, path: str, branch: str = "main") -> Optional[str]:
        """Get the content of a file from the repository"""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}",
                headers=self.headers,
                params={"ref": branch}
            )
            if response.status_code == 200:
                data = response.json()
                if data.get('encoding') == 'base64':
                    return base64.b64decode(data.get('content', '')).decode('utf-8')
            return None
    
    async def pull_project(self, repo_url: str) -> Dict:
        """
        Pull files from a GitHub repository
        
        Args:
            repo_url: GitHub repository URL
            
        Returns:
            Dict with success status, message, and files
        """
        try:
            owner, repo = self._parse_repo_url(repo_url)
            
            # Verify token
            if not await self.verify_token():
                return {
                    "success": False,
                    "message": "Invalid GitHub token",
                    "files": []
                }
            
            # Get default branch
            default_branch = await self.get_default_branch(owner, repo)
            branch_sha = await self.get_branch_sha(owner, repo, default_branch)
            
            if not branch_sha:
                return {
                    "success": False,
                    "message": "Could not find default branch",
                    "files": []
                }
            
            # Get tree
            tree_data = await self.get_tree(owner, repo, branch_sha)
            if not tree_data:
                return {
                    "success": False,
                    "message": "Could not fetch repository tree",
                    "files": []
                }
            
            # Filter and fetch files (exclude directories, README, etc.)
            files = []
            code_extensions = ['.js', '.jsx', '.ts', '.tsx', '.py', '.java', '.cpp', '.c', '.h', 
                            '.cs', '.go', '.rs', '.rb', '.php', '.html', '.css', '.scss', '.json',
                            '.xml', '.yaml', '.yml', '.md', '.txt', '.sql', '.sh', '.bash']
            
            for item in tree_data.get('tree', []):
                if item.get('type') == 'blob':
                    path = item.get('path', '')
                    # Skip hidden files and non-code files
                    if not path.startswith('.') and any(path.endswith(ext) for ext in code_extensions):
                        content = await self.get_file_content(owner, repo, path, default_branch)
                        if content:
                            files.append({
                                "name": path,
                                "content": content,
                                "type": "file"
                            })
            
            return {
                "success": True,
                "message": f"Successfully pulled {len(files)} files from {owner}/{repo}",
                "files": files
            }
            
        except Exception as e:
            logger.exception("GitHub pull error")
            return {
                "success": False,
                "message": f"GitHub pull failed: {str(e)}",
                "files": []
            }


    async def push_files(
        self, 
        repo_url: str, 
        files: Dict[str, str],
        commit_message: str = "Update from KSR Shiesty Vibes IDE"
    ) -> Dict:
        """
        Push files to GitHub repository
        
        Args:
            repo_url: GitHub repository URL
            files: Dict mapping file paths to content
            commit_message: Commit message
            
        Returns:
            Dict with success status and commit SHA
        """
        try:
            owner, repo = self._parse_repo_url(repo_url)
            
            # Verify token
            if not await self.verify_token():
                return {
                    "success": False,
                    "error": "Invalid GitHub token"
                }
            
            # Get default branch and latest commit
            default_branch = await self.get_default_branch(owner, repo)
            branch_sha = await self.get_branch_sha(owner, repo, default_branch)
            
            if not branch_sha:
                return {
                    "success": False,
                    "error": f"Could not find branch '{default_branch}'"
                }
            
            # Prepare files for commit
            files_to_push = [
                {"path": path, "content": content}
                for path, content in files.items()
            ]
            
            # Get the base tree
            tree_data = await self.get_tree(owner, repo, branch_sha)
            if not tree_data:
                return {
                    "success": False,
                    "error": "Could not fetch repository tree"
                }
            
            base_tree_sha = tree_data.get('sha')
            
            # Create new tree with files
            new_tree_sha = await self.create_tree(owner, repo, base_tree_sha, files_to_push)
            if not new_tree_sha:
                return {
                    "success": False,
                    "error": "Failed to create file tree"
                }
            
            # Create commit
            commit_sha = await self.create_commit(owner, repo, commit_message, new_tree_sha, branch_sha)
            if not commit_sha:
                return {
                    "success": False,
                    "error": "Failed to create commit"
                }
            
            # Update branch reference
            if not await self.update_ref(owner, repo, default_branch, commit_sha):
                return {
                    "success": False,
                    "error": "Failed to update branch"
                }
            
            return {
                "success": True,
                "commit_sha": commit_sha
            }
            
        except Exception as e:
            logger.exception("GitHub push error")
            return {
                "success": False,
                "error": str(e)
            }


# Singleton instance factory
def create_github_service(token: str) -> GitHubService:
    """Create a GitHubService instance with the given token"""
    return GitHubService(token)
