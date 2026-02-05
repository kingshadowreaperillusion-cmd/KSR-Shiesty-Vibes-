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


@router.post("/connect")
async def connect_github(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Connect GitHub account and get user profile"""
    token = data.get('token')
    if not token:
        raise HTTPException(status_code=400, detail="Token is required")
    
    github = create_github_service(token)
    user_info = await github.verify_token()
    
    if user_info:
        # Store token in user's settings (in production, encrypt this)
        from motor.motor_asyncio import AsyncIOMotorClient
        import os
        
        MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
        DB_NAME = os.environ.get('DB_NAME', 'replit_clone')
        client = AsyncIOMotorClient(MONGO_URL)
        db = client[DB_NAME]
        
        # Update user with GitHub info
        await db.users.update_one(
            {"id": current_user["id"]},
            {
                "$set": {
                    "github_connected": True,
                    "github_username": user_info.get("login"),
                    "github_avatar": user_info.get("avatar_url"),
                    "github_token": token  # In production, encrypt this!
                }
            }
        )
        
        return {
            "success": True,
            "user": {
                "login": user_info.get("login"),
                "name": user_info.get("name"),
                "avatar_url": user_info.get("avatar_url"),
                "public_repos": user_info.get("public_repos"),
                "followers": user_info.get("followers"),
                "html_url": user_info.get("html_url")
            }
        }
    else:
        raise HTTPException(status_code=401, detail="Invalid GitHub token")


@router.get("/repos")
async def list_user_repos(
    token: str,
    page: int = 1,
    current_user: dict = Depends(get_current_user)
):
    """List user's GitHub repositories"""
    github = create_github_service(token)
    repos = await github.get_user_repos(per_page=30, page=page)
    
    return {
        "success": True,
        "repos": repos,
        "page": page
    }


@router.post("/import")
async def import_repo(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Import a GitHub repository as a new project"""
    token = data.get('token')
    repo_url = data.get('repo_url')
    
    if not token or not repo_url:
        raise HTTPException(status_code=400, detail="Token and repo_url are required")
    
    github = create_github_service(token)
    
    # Parse repo URL
    try:
        # Handle various URL formats
        repo_url = repo_url.rstrip('/')
        if repo_url.endswith('.git'):
            repo_url = repo_url[:-4]
        parts = repo_url.split('/')
        owner, repo = parts[-2], parts[-1]
    except:
        raise HTTPException(status_code=400, detail="Invalid repository URL")
    
    # Import the repo
    result = await github.import_repo_as_project(owner, repo)
    
    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("error", "Import failed"))
    
    # Create project in database
    from motor.motor_asyncio import AsyncIOMotorClient
    import os
    import uuid
    from datetime import datetime, timezone
    
    MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME = os.environ.get('DB_NAME', 'replit_clone')
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    project_data = result["project"]
    project_id = str(uuid.uuid4())
    
    # Add file IDs
    for file in project_data["files"]:
        file["id"] = str(uuid.uuid4())
    
    new_project = {
        "id": project_id,
        "user_id": current_user["id"],
        "name": project_data["name"],
        "description": project_data.get("description", ""),
        "language": project_data["language"],
        "files": project_data["files"],
        "github_url": project_data.get("github_url"),
        "github_repo": project_data.get("github_repo"),
        "github_branch": project_data.get("default_branch", "main"),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "imported_from_github": True
    }
    
    await db.projects.insert_one(new_project)
    
    return {
        "success": True,
        "project": {
            "id": project_id,
            "name": new_project["name"],
            "language": new_project["language"],
            "file_count": len(new_project["files"]),
            "github_repo": new_project.get("github_repo")
        },
        "message": f"Imported {len(project_data['files'])} files from {owner}/{repo}"
    }



@router.post("/push")
async def push_to_github(
    request: GitHubPushRequest,
    current_user: dict = Depends(get_current_user)
):
    """Push project files to a GitHub repository (alias for /sync)"""
    from motor.motor_asyncio import AsyncIOMotorClient
    import os
    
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
    
    # Get files from the files collection
    files_cursor = db.files.find({"project_id": request.project_id}, {"_id": 0})
    files_list = await files_cursor.to_list(length=100)
    
    files_to_push = {}
    for file in files_list:
        files_to_push[file.get('name', 'unnamed')] = file.get('content', '')
    
    # Also check embedded files in project doc
    for file in project.get('files', []):
        if file.get('name') not in files_to_push:
            files_to_push[file['name']] = file.get('content', '')
    
    if not files_to_push:
        raise HTTPException(status_code=400, detail="No files to push")
    
    # Push to GitHub
    result = await github.push_files(
        repo_url=request.repo_url,
        files=files_to_push,
        commit_message=request.commit_message
    )
    
    if result.get('success'):
        return {
            "success": True,
            "message": "Files synced to GitHub",
            "commit_sha": result.get('commit_sha'),
            "synced_files": list(files_to_push.keys())
        }
    else:
        raise HTTPException(status_code=500, detail=result.get('error', 'Push failed'))


@router.post("/pull")
async def pull_from_github(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Pull files from a GitHub repository into a project"""
    from motor.motor_asyncio import AsyncIOMotorClient
    import os
    import uuid
    from datetime import datetime, timezone
    
    token = data.get('token')
    repo_url = data.get('repo_url')
    project_id = data.get('project_id')
    
    if not token or not repo_url or not project_id:
        raise HTTPException(status_code=400, detail="token, repo_url, and project_id are required")
    
    MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME = os.environ.get('DB_NAME', 'replit_clone')
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]
    
    # Verify project ownership
    project = await db.projects.find_one({
        "id": project_id,
        "user_id": current_user['id']
    })
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Parse repo URL
    try:
        repo_url = repo_url.rstrip('/')
        if repo_url.endswith('.git'):
            repo_url = repo_url[:-4]
        parts = repo_url.split('/')
        owner, repo = parts[-2], parts[-1]
    except:
        raise HTTPException(status_code=400, detail="Invalid repository URL")
    
    # Import from GitHub
    github = create_github_service(token)
    result = await github.import_repo_as_project(owner, repo)
    
    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("error", "Import failed"))
    
    # Update project files
    project_data = result["project"]
    
    # Remove old files
    await db.files.delete_many({"project_id": project_id})
    
    # Add new files
    for file in project_data["files"]:
        new_file = {
            "id": str(uuid.uuid4()),
            "project_id": project_id,
            "name": file.get("path", file.get("name")),
            "content": file.get("content", ""),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        await db.files.insert_one(new_file)
    
    # Update project timestamp
    await db.projects.update_one(
        {"id": project_id},
        {"$set": {
            "updated_at": datetime.now(timezone.utc).isoformat(),
            "github_url": project_data.get("github_url"),
            "github_repo": project_data.get("github_repo")
        }}
    )
    
    return {
        "success": True,
        "message": f"Pulled {len(project_data['files'])} files from {owner}/{repo}",
        "files_count": len(project_data['files'])
    }


@router.post("/verify")
async def verify_github_token_simple(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Simple GitHub token verification endpoint"""
    token = data.get('token')
    if not token:
        raise HTTPException(status_code=400, detail="Token is required")
    
    github = create_github_service(token)
    user_info = await github.verify_token()
    
    if user_info:
        return {
            "valid": True,
            "user": user_info.get("login")
        }
    else:
        return {
            "valid": False,
            "error": "Invalid token"
        }