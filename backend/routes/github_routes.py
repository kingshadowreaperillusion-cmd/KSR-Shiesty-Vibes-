"""
GitHub Sync Routes for KSR Shiesty Vibes IDE
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
import logging

from models import GitHubPushRequest, GitHubPullRequest
from auth import get_current_user
from github_service import create_github_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/github", tags=["GitHub"])


@router.post("/verify-token")
async def verify_github_token(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Verify a GitHub personal access token"""
    token = data.get('token')
    if not token:
        raise HTTPException(status_code=400, detail="Token is required")
    
    github = create_github_service(token)
    user_info = await github.verify_token()
    
    if user_info:
        return {
            "success": True,
            "user": user_info
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid GitHub token")


@router.post("/sync")
async def sync_to_github(
    request: GitHubPushRequest,
    current_user: dict = Depends(get_current_user),
    projects_collection=None  # Will be injected
):
    """Push project files to a GitHub repository"""
    from motor.motor_asyncio import AsyncIOMotorClient
    import os
    
    # Get MongoDB connection
    MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME = os.environ.get('DB_NAME', 'replit_clone')
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    projects_collection = db.projects
    
    # Verify project ownership
    project = await projects_collection.find_one({
        "id": request.project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    github = create_github_service(request.token)
    
    # Prepare files for push
    files_to_push = {}
    for file in project.get('files', []):
        files_to_push[file['name']] = file.get('content', '')
    
    # Push to GitHub
    result = await github.push_files(
        repo_url=request.repo_url,
        files=files_to_push,
        commit_message=request.commit_message
    )
    
    if result['success']:
        return {
            "success": True,
            "message": "Files synced to GitHub",
            "commit_sha": result.get('commit_sha'),
            "synced_files": list(files_to_push.keys())
        }
    else:
        raise HTTPException(status_code=500, detail=result.get('error', 'Sync failed'))


@router.get("/repos")
async def list_user_repos(
    token: str,
    current_user: dict = Depends(get_current_user)
):
    """List user's GitHub repositories"""
    github = create_github_service(token)
    repos = await github.list_repos()
    
    return {
        "success": True,
        "repos": repos
    }
