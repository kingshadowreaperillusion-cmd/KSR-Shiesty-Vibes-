"""
Project Routes - Project and file management endpoints
"""

from fastapi import UploadFile, File as FastAPIFile
import zipfile
import io
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from typing import List
import uuid
import secrets
import logging

from models import Project, ProjectCreate, ProjectUpdate, File, FileCreate, FileUpdate
from auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Projects"])

# These will be injected from main server
projects_collection = None
db = None


def init_project_routes(projects_coll, database):
    """Initialize route dependencies"""
    global projects_collection, db
    projects_collection = projects_coll
    db = database


# ============= Project Templates =============

PROJECT_TEMPLATES = {
    'javascript': {
        'name': 'JavaScript Project',
        'language': 'javascript',
        'description': 'Basic JavaScript project',
        'files': [
            {'name': 'index.js', 'content': '// Welcome to KSR Shiesty Vibes IDE\nconsole.log("Hello, World!");'}
        ]
    },
    'python': {
        'name': 'Python Project',
        'language': 'python',
        'description': 'Basic Python project',
        'files': [
            {'name': 'main.py', 'content': '# Welcome to KSR Shiesty Vibes IDE\nprint("Hello, World!")'}
        ]
    },
    'html': {
        'name': 'HTML/CSS/JS Project',
        'language': 'html',
        'description': 'Web project with HTML, CSS, and JavaScript',
        'files': [
            {'name': 'index.html', 'content': '<!DOCTYPE html>\n<html>\n<head>\n    <title>My Project</title>\n    <link rel="stylesheet" href="styles.css">\n</head>\n<body>\n    <h1>Hello, World!</h1>\n    <script src="script.js"></script>\n</body>\n</html>'},
            {'name': 'styles.css', 'content': 'body {\n    font-family: Arial, sans-serif;\n    background: #1a1a2e;\n    color: white;\n    display: flex;\n    justify-content: center;\n    align-items: center;\n    min-height: 100vh;\n    margin: 0;\n}'},
            {'name': 'script.js', 'content': 'console.log("Page loaded!");'}
        ]
    },
    'react': {
        'name': 'React Project',
        'language': 'javascript',
        'description': 'React component project',
        'files': [
            {'name': 'App.jsx', 'content': 'import React from "react";\n\nfunction App() {\n    return (\n        <div className="app">\n            <h1>Hello, React!</h1>\n        </div>\n    );\n}\n\nexport default App;'},
            {'name': 'index.js', 'content': 'import React from "react";\nimport ReactDOM from "react-dom";\nimport App from "./App";\n\nReactDOM.render(<App />, document.getElementById("root"));'}
        ]
    },
    'game': {
        'name': 'Game Canvas Project',
        'language': 'javascript',
        'description': 'HTML5 Canvas game starter',
        'files': [
            {'name': 'game.html', 'content': '<!DOCTYPE html>\n<html>\n<head>\n    <title>Canvas Game</title>\n    <style>\n        body { margin: 0; background: #000; display: flex; justify-content: center; align-items: center; min-height: 100vh; }\n        canvas { border: 2px solid #fff; }\n    </style>\n</head>\n<body>\n    <canvas id="gameCanvas" width="800" height="600"></canvas>\n    <script src="game.js"></script>\n</body>\n</html>'},
            {'name': 'game.js', 'content': 'const canvas = document.getElementById("gameCanvas");\nconst ctx = canvas.getContext("2d");\n\nlet x = canvas.width / 2;\nlet y = canvas.height / 2;\nlet dx = 2;\nlet dy = 2;\nconst radius = 20;\n\nfunction draw() {\n    ctx.clearRect(0, 0, canvas.width, canvas.height);\n    \n    ctx.beginPath();\n    ctx.arc(x, y, radius, 0, Math.PI * 2);\n    ctx.fillStyle = "#a855f7";\n    ctx.fill();\n    ctx.closePath();\n    \n    if (x + dx > canvas.width - radius || x + dx < radius) dx = -dx;\n    if (y + dy > canvas.height - radius || y + dy < radius) dy = -dy;\n    \n    x += dx;\n    y += dy;\n    \n    requestAnimationFrame(draw);\n}\n\ndraw();'}
        ]
    }
}


# ============= Project Endpoints =============

@router.get("/projects")
async def get_projects(current_user: dict = Depends(get_current_user)):
    """Get all projects for the current user"""
    cursor = projects_collection.find(
        {"user_id": current_user['id']},
        {"_id": 0}
    ).sort("updated_at", -1)
    
    projects = await cursor.to_list(length=100)
    return projects


@router.post("/projects", response_model=Project)
async def create_project(
    project_data: ProjectCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new project"""
    project = Project(
        user_id=current_user['id'],
        name=project_data.name,
        language=project_data.language,
        description=project_data.description
    )
    
    project_dict = project.dict()
    await projects_collection.insert_one(project_dict)
    
    # Create default file based on language
    default_files = {
        'javascript': ('index.js', '// Start coding!\nconsole.log("Hello, World!");'),
        'python': ('main.py', '# Start coding!\nprint("Hello, World!")'),
        'html': ('index.html', '<!DOCTYPE html>\n<html>\n<head>\n    <title>My Project</title>\n</head>\n<body>\n    <h1>Hello, World!</h1>\n</body>\n</html>'),
        'typescript': ('index.ts', '// Start coding!\nconsole.log("Hello, TypeScript!");'),
        'css': ('styles.css', '/* Start styling! */\nbody {\n    font-family: Arial, sans-serif;\n}'),
    }
    
    if project_data.language in default_files:
        filename, content = default_files[project_data.language]
        default_file = File(
            project_id=project.id,
            name=filename,
            content=content
        )
        await db.files.insert_one(default_file.dict())
    
    return project


@router.get("/projects/{project_id}", response_model=Project)
async def get_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get a specific project with its files"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']},
        {"_id": 0}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Get files for the project
    files_cursor = db.files.find({"project_id": project_id}, {"_id": 0})
    files = await files_cursor.to_list(length=100)
    project['files'] = files
    
    return project


@router.put("/projects/{project_id}", response_model=Project)
async def update_project(
    project_id: str,
    project_update: ProjectUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a project"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    update_data = {k: v for k, v in project_update.dict().items() if v is not None}
    update_data['updated_at'] = datetime.utcnow()
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": update_data}
    )
    
    updated_project = await projects_collection.find_one(
        {"id": project_id},
        {"_id": 0}
    )
    
    return updated_project


@router.delete("/projects/{project_id}")
async def delete_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a project and its files"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Delete all files in the project
    await db.files.delete_many({"project_id": project_id})
    
    # Delete the project
    await projects_collection.delete_one({"id": project_id})
    
    return {"message": "Project deleted successfully"}


@router.post("/projects/{project_id}/share")
async def share_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Generate a share link for a project"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Generate share token
    share_token = secrets.token_urlsafe(16)
    
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"share_token": share_token, "is_shared": True}}
    )
    
    return {"share_token": share_token, "share_url": f"/projects/share/{share_token}"}


@router.get("/projects/share/{token}")
async def get_shared_project(token: str):
    """Get a shared project by token"""
    project = await projects_collection.find_one(
        {"share_token": token, "is_shared": True},
        {"_id": 0}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Shared project not found")
    
    return project


# ============= File Management =============

@router.post("/projects/{project_id}/files")
async def create_file(
    project_id: str,
    file_data: FileCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new file in a project"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = File(
        project_id=project_id,
        name=file_data.name,
        content=file_data.content or ""
    )
    
    await db.files.insert_one(file.dict())
    
    # Update project timestamp
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"updated_at": datetime.utcnow()}}
    )
    
    return {"id": file.id, "name": file.name, "content": file.content}


@router.put("/projects/{project_id}/files/{file_id}")
async def update_file(
    project_id: str,
    file_id: str,
    file_update: FileUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a file's content"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = await db.files.find_one({"id": file_id, "project_id": project_id})
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    update_data = {k: v for k, v in file_update.dict().items() if v is not None}
    update_data['updated_at'] = datetime.utcnow()
    
    await db.files.update_one(
        {"id": file_id},
        {"$set": update_data}
    )
    
    # Update project timestamp
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"updated_at": datetime.utcnow()}}
    )
    
    updated_file = await db.files.find_one({"id": file_id}, {"_id": 0})
    return updated_file


@router.delete("/projects/{project_id}/files/{file_id}")
async def delete_file(
    project_id: str,
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a file"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = await db.files.find_one({"id": file_id, "project_id": project_id})
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    await db.files.delete_one({"id": file_id})
    
    return {"message": "File deleted successfully"}


# ============= Enhanced File Management =============

@router.post("/projects/{project_id}/files/create")
async def create_file_enhanced(
    project_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Enhanced file/folder creation"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    name = data.get('name', 'untitled')
    item_type = data.get('type', 'file')
    parent_id = data.get('parent_id')
    content = data.get('content', '')
    
    file = File(
        project_id=project_id,
        name=name,
        content=content if item_type == 'file' else None
    )
    
    file_dict = file.dict()
    file_dict['type'] = item_type
    file_dict['parent_id'] = parent_id
    
    await db.files.insert_one(file_dict)
    
    # Update project timestamp
    await projects_collection.update_one(
        {"id": project_id},
        {"$set": {"updated_at": datetime.utcnow()}}
    )
    
    return {"id": file.id, "name": file.name, "type": item_type, "content": content}


@router.put("/projects/{project_id}/files/{file_id}/rename")
async def rename_file(
    project_id: str,
    file_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Rename a file"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    new_name = data.get('name')
    if not new_name:
        raise HTTPException(status_code=400, detail="New name required")
    
    file = await db.files.find_one({"id": file_id, "project_id": project_id})
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    await db.files.update_one(
        {"id": file_id},
        {"$set": {"name": new_name, "updated_at": datetime.utcnow()}}
    )
    
    updated_file = await db.files.find_one({"id": file_id}, {"_id": 0})
    return updated_file


@router.delete("/projects/{project_id}/files/{file_id}/remove")
async def remove_file(
    project_id: str,
    file_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Remove a file/folder"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    file = await db.files.find_one({"id": file_id, "project_id": project_id})
    
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    
    # If it's a folder, delete all children
    if file.get('type') == 'folder':
        await db.files.delete_many({"parent_id": file_id})
    
    await db.files.delete_one({"id": file_id})
    
    return {"message": "File deleted successfully"}


# ============= Templates =============

@router.get("/templates")
async def get_templates():
    """Get available project templates"""
    templates = []
    for key, template in PROJECT_TEMPLATES.items():
        templates.append({
            'id': key,
            'name': template['name'],
            'language': template['language'],
            'description': template['description']
        })
    return templates


@router.post("/projects/from-template")
async def create_from_template(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Create a project from a template"""
    template_id = data.get('template_id')
    custom_name = data.get('name')
    
    if template_id not in PROJECT_TEMPLATES:
        raise HTTPException(status_code=400, detail="Invalid template")
    
    template = PROJECT_TEMPLATES[template_id]
    
    # Create project
    project = Project(
        user_id=current_user['id'],
        name=custom_name or template['name'],
        language=template['language'],
        description=template['description']
    )
    
    await projects_collection.insert_one(project.dict())
    
    # Create template files
    for file_template in template['files']:
        file = File(
            project_id=project.id,
            name=file_template['name'],
            content=file_template['content']
        )
        await db.files.insert_one(file.dict())
    
    # Return with files
    files_cursor = db.files.find({"project_id": project.id}, {"_id": 0})
    files = await files_cursor.to_list(length=100)
    
    project_dict = project.dict()
    project_dict['files'] = files
    
    return project_dict



# ============= Project Upload from ZIP =============

@router.post("/projects/{project_id}/upload")
async def upload_project_zip(
    project_id: str,
    file: UploadFile = FastAPIFile(...),
    current_user: dict = Depends(get_current_user)
):
    """Upload and extract a zip file into an existing project"""
    project = await projects_collection.find_one(
        {"id": project_id, "user_id": current_user['id']}
    )
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not file.filename.endswith('.zip'):
        raise HTTPException(status_code=400, detail="Only .zip files are supported")
    
    try:
        # Read and extract zip
        content = await file.read()
        zip_buffer = io.BytesIO(content)
        
        files_created = []
        with zipfile.ZipFile(zip_buffer, 'r') as zip_ref:
            for zip_info in zip_ref.infolist():
                # Skip directories and hidden files
                if zip_info.is_dir() or zip_info.filename.startswith('__') or '/.git/' in zip_info.filename:
                    continue
                
                # Get the relative filename (remove root folder if present)
                filename = zip_info.filename
                parts = filename.split('/')
                if len(parts) > 1:
                    # Remove root folder from path
                    filename = '/'.join(parts[1:]) if parts[0] else filename
                
                if not filename or filename.startswith('.'):
                    continue
                
                # Read file content
                try:
                    file_content = zip_ref.read(zip_info).decode('utf-8')
                except UnicodeDecodeError:
                    # Skip binary files
                    continue
                
                # Limit file size
                if len(file_content) > 500000:  # 500KB limit per file
                    continue
                
                # Create file in database
                new_file = File(
                    project_id=project_id,
                    name=filename,
                    content=file_content
                )
                await db.files.insert_one(new_file.dict())
                files_created.append(filename)
        
        # Update project timestamp
        await projects_collection.update_one(
            {"id": project_id},
            {"$set": {"updated_at": datetime.utcnow()}}
        )
        
        return {
            "success": True,
            "message": f"Uploaded {len(files_created)} files",
            "files": files_created[:20]  # Return first 20 file names
        }
        
    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid zip file")
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail="Failed to process zip file")