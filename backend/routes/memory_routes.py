"""
Project Memory API Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
import logging

from project_memory_service import get_project_memory

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/memory", tags=["memory"])

# Auth dependency (copied from other routes)
from routes.auth_routes import get_current_user


@router.post("/record")
async def record_project(
    data: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Record a new project in memory"""
    memory_service = get_project_memory()
    if not memory_service:
        raise HTTPException(status_code=500, detail="Memory service not initialized")
    
    result = await memory_service.record_project_creation(
        user_id=current_user["id"],
        project_id=data.get("project_id"),
        project_name=data.get("project_name"),
        description=data.get("description", ""),
        tech_stack=data.get("tech_stack", {}),
        file_structure=data.get("file_structure", []),
        intent=data.get("intent", ""),
        agent_session_id=data.get("agent_session_id")
    )
    
    return {"success": True, "memory": result}


@router.get("/history")
async def get_project_history(
    limit: int = 20,
    tech: str = None,
    current_user: dict = Depends(get_current_user)
):
    """Get user's project history"""
    memory_service = get_project_memory()
    if not memory_service:
        raise HTTPException(status_code=500, detail="Memory service not initialized")
    
    projects = await memory_service.get_user_project_history(
        user_id=current_user["id"],
        limit=limit,
        include_tech=tech
    )
    
    return {"success": True, "projects": projects, "count": len(projects)}


@router.post("/context")
async def get_agent_context(
    data: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Get rich context for the autonomous agent"""
    memory_service = get_project_memory()
    if not memory_service:
        raise HTTPException(status_code=500, detail="Memory service not initialized")
    
    context = await memory_service.get_context_for_agent(
        user_id=current_user["id"],
        current_intent=data.get("intent", "")
    )
    
    return {"success": True, **context}


@router.get("/related")
async def get_related_projects(
    intent: str,
    current_user: dict = Depends(get_current_user)
):
    """Find projects related to current intent"""
    memory_service = get_project_memory()
    if not memory_service:
        raise HTTPException(status_code=500, detail="Memory service not initialized")
    
    related = await memory_service.get_related_projects(
        user_id=current_user["id"],
        current_intent=intent
    )
    
    return {"success": True, "related": related}


@router.post("/connect")
async def connect_projects(
    data: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Add a connection between two projects"""
    memory_service = get_project_memory()
    if not memory_service:
        raise HTTPException(status_code=500, detail="Memory service not initialized")
    
    success = await memory_service.add_project_connection(
        user_id=current_user["id"],
        project_id=data.get("project_id"),
        connected_project_id=data.get("connected_project_id"),
        connection_type=data.get("connection_type", "integrates_with")
    )
    
    return {"success": success}


@router.put("/summary/{project_id}")
async def update_project_summary(
    project_id: str,
    data: Dict[str, Any],
    current_user: dict = Depends(get_current_user)
):
    """Update project with AI-generated summary"""
    memory_service = get_project_memory()
    if not memory_service:
        raise HTTPException(status_code=500, detail="Memory service not initialized")
    
    success = await memory_service.update_project_summary(
        user_id=current_user["id"],
        project_id=project_id,
        summary=data.get("summary", ""),
        features=data.get("features"),
        lessons_learned=data.get("lessons_learned")
    )
    
    return {"success": success}
