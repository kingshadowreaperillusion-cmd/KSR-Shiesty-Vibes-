"""
AI Team Routes for KSR Shiesty Vibes IDE
Phase 3, 4 & 5: Smart routing, model pools, analytics, orchestration
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Optional

from models import AITeamChatRequest
from auth import get_current_user
from ai_service import get_ai_response, get_ai_personalities
from ai_team_advanced import (
    memory_store, 
    get_routing_decision, 
    classify_task,
    get_complexity_score,
    get_ai_team_config,
    get_session_summary,
    MODEL_POOLS,
    SPECIALIST_POOLS
)
from ai_orchestration import (
    orchestration_engine,
    code_review_engine,
    detect_orchestration_need,
    start_orchestration,
    get_orchestration_step,
    complete_orchestration_step,
    get_orchestration_summary,
    review_code as run_code_review,
    get_available_patterns
)

router = APIRouter(prefix="/ai", tags=["AI Team"])


@router.get("/personalities")
async def get_personalities():
    """Get all AI team personalities"""
    personalities = get_ai_personalities()
    return {
        "success": True,
        "personalities": {
            key: {
                "name": p["name"],
                "icon": p["icon"],
                "role": p["role"]
            }
            for key, p in personalities.items()
        }
    }


@router.post("/chat")
async def ai_chat(
    request: AITeamChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Send a message to an AI team member
    
    Phase 3 & 4 Enhanced:
    - Smart routing with 'auto' ai_type
    - Model pool management with fallbacks
    - Context memory for conversation continuity
    - User preference integration
    - Analytics tracking
    """
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    session_id = request.session_id or f"{current_user['id']}_{request.ai_type}"
    
    response = await get_ai_response(
        ai_type=request.ai_type,
        user_message=request.message,
        code_context=request.code_context,
        language=request.language,
        session_id=session_id,
        user_id=current_user['id']
    )
    
    if "error" in response and not response.get("success"):
        raise HTTPException(status_code=500, detail=response["error"])
    
    return response


@router.post("/smart-route")
async def smart_route_request(
    request: AITeamChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 3: Smart routing endpoint
    Analyzes the request and suggests the best AI agent
    """
    routing = get_routing_decision(
        user_id=current_user['id'],
        message=request.message,
        code_context=request.code_context,
        requested_agent=request.ai_type if request.ai_type != "auto" else None
    )
    
    return {
        "success": True,
        "routing": routing,
        "suggested_agent": routing["agent"],
        "task_type": routing["task_type"],
        "complexity": routing["complexity"],
        "specialists": routing.get("specialists", [])
    }


@router.get("/team-config")
async def get_team_configuration(current_user: dict = Depends(get_current_user)):
    """
    Phase 3: Get full AI team configuration
    Returns model pools and specialist info
    """
    return {
        "success": True,
        "config": get_ai_team_config(),
        "model_pools": {
            key: {
                "primary": pool["primary"],
                "fallback_count": len(pool.get("fallback", [])),
                "specialization": pool["specialization"]
            }
            for key, pool in MODEL_POOLS.items()
        },
        "specialists": {
            key: {
                "name": spec["name"],
                "icon": spec["icon"],
                "role": spec["role"],
                "specialization": spec["specialization"]
            }
            for key, spec in SPECIALIST_POOLS.items()
        }
    }


@router.get("/user-analytics")
async def get_user_ai_analytics(current_user: dict = Depends(get_current_user)):
    """
    Phase 4: Get user's AI usage analytics
    """
    summary = get_session_summary(current_user['id'])
    
    return {
        "success": True,
        "analytics": summary,
        "recommendations": _get_personalized_recommendations(current_user['id'])
    }


def _get_personalized_recommendations(user_id: str) -> list:
    """Generate personalized recommendations based on usage"""
    analytics = memory_store.get_user_analytics(user_id)
    recommendations = []
    
    total_requests = analytics.get("total_requests", 0)
    tasks_by_type = analytics.get("tasks_by_type", {})
    
    if total_requests == 0:
        recommendations.append({
            "type": "getting_started",
            "message": "Try asking Dooski to generate some code, or ask Drewski to explain a concept!",
            "agent": "dooski"
        })
    elif total_requests > 10:
        if tasks_by_type:
            most_common = max(tasks_by_type.items(), key=lambda x: x[1])
            if most_common[0] == "code_generation":
                recommendations.append({
                    "type": "efficiency",
                    "message": "You generate a lot of code! Try using King Shadow Reaper for complex architecture planning first.",
                    "agent": "king"
                })
            elif most_common[0] == "explanation":
                recommendations.append({
                    "type": "learning",
                    "message": "Great learning habit! Consider using Drewski's /teach command for structured tutorials.",
                    "agent": "drewski"
                })
    
    return recommendations


@router.post("/preferences")
async def update_user_preferences(
    preferences: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Phase 4: Update user preferences for AI responses
    """
    valid_keys = ["verbosity", "expertise_level", "preferred_agent", "code_style"]
    
    for key, value in preferences.items():
        if key in valid_keys:
            memory_store.update_user_preference(current_user['id'], key, value)
    
    return {
        "success": True,
        "message": "Preferences updated",
        "preferences": memory_store.get_user_preferences(current_user['id'])
    }


@router.get("/preferences")
async def get_user_preferences(current_user: dict = Depends(get_current_user)):
    """
    Phase 4: Get user's AI preferences
    """
    return {
        "success": True,
        "preferences": memory_store.get_user_preferences(current_user['id']),
        "available_options": {
            "verbosity": ["concise", "normal", "detailed"],
            "expertise_level": ["beginner", "intermediate", "expert"],
            "preferred_agent": ["dooski", "drewski", "king", "emperor", "auto"],
            "code_style": ["minimal", "documented", "verbose"]
        }
    }


@router.get("/agent-stats")
async def get_agent_statistics(current_user: dict = Depends(get_current_user)):
    """
    Phase 4: Get performance statistics for all agents
    """
    agent_stats = memory_store.get_agent_analytics()
    
    return {
        "success": True,
        "agents": {
            agent: {
                "total_requests": stats["total_requests"],
                "success_rate": (
                    (stats["successful"] / max(stats["total_requests"], 1)) * 100
                ),
                "avg_tokens": round(stats["avg_tokens"], 2),
                "top_tasks": dict(sorted(
                    stats["common_tasks"].items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:3])
            }
            for agent, stats in agent_stats.items()
        }
    }


# ============= Phase 5: Multi-Agent Orchestration =============

@router.post("/orchestrate/detect")
async def detect_orchestration_need(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Detect if a task requires multi-agent orchestration"""
    task = data.get("task", "")
    code_context = data.get("code_context", "")
    
    detection = orchestration_manager.detect_orchestration_need(task, code_context)
    return {"success": True, "detection": detection}


@router.post("/orchestrate/start")
async def start_orchestration(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Start a multi-agent orchestration chain"""
    pattern = data.get("pattern", "full_feature")
    task = data.get("task", "")
    code_context = data.get("code_context", "")
    language = data.get("language", "javascript")
    
    chain = await orchestration_manager.start_chain(
        user_id=current_user["id"],
        pattern=pattern,
        task=task,
        code_context=code_context,
        language=language
    )
    
    return {"success": True, "chain": chain}


@router.get("/orchestrate/{chain_id}/next")
async def get_next_orchestration_step(
    chain_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get the next step in an orchestration chain"""
    next_step = await orchestration_manager.get_next_step(chain_id)
    
    if not next_step:
        return {
            "success": True,
            "complete": True,
            "message": "Orchestration chain complete"
        }
    
    return {
        "success": True,
        "complete": False,
        "step": next_step
    }


@router.post("/orchestrate/{chain_id}/complete")
async def complete_orchestration_step(
    chain_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Mark current step as complete and get next"""
    step_result = data.get("step_result", "")
    
    result = await orchestration_manager.complete_step(
        chain_id=chain_id,
        step_result=step_result
    )
    
    return {"success": True, **result}


@router.get("/orchestrate/{chain_id}/summary")
async def get_orchestration_summary(
    chain_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get summary of an orchestration chain"""
    summary = await orchestration_manager.get_chain_summary(chain_id)
    
    if not summary:
        raise HTTPException(status_code=404, detail="Chain not found")
    
    return {"success": True, "summary": summary}


@router.get("/orchestrate/patterns")
async def get_orchestration_patterns():
    """Get available orchestration patterns"""
    return {
        "success": True,
        "patterns": orchestration_manager.get_available_patterns()
    }


@router.post("/code-review")
async def run_code_review(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Run automated code review using orchestration"""
    code = data.get("code", "")
    language = data.get("language", "javascript")
    
    if not code:
        raise HTTPException(status_code=400, detail="Code is required")
    
    review = await orchestration_manager.run_code_review(
        code=code,
        language=language,
        user_id=current_user["id"]
    )
    
    return {"success": True, "review": review}

