"""
AI Team Routes for KSR Shiesty Vibes IDE
Phase 3, 4 & 5: Smart routing, model pools, analytics, orchestration
Phase 6: Autonomous Agent
"""

import re
import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Optional

logger = logging.getLogger(__name__)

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
async def detect_orchestration_need_endpoint(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Detect if a task requires multi-agent orchestration"""
    task = data.get("task", "")
    
    detection = detect_orchestration_need(task)
    return {"success": True, "detection": detection}


@router.post("/orchestrate/start")
async def start_orchestration_endpoint(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Start a multi-agent orchestration chain"""
    pattern = data.get("pattern", "full_feature")
    task = data.get("task", "")
    
    chain = start_orchestration(
        user_id=current_user["id"],
        message=task,
        pattern=pattern
    )
    
    return {"success": True, "chain": chain}


@router.get("/orchestrate/{chain_id}/next")
async def get_next_orchestration_step_endpoint(
    chain_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get the next step in an orchestration chain"""
    next_step = get_orchestration_step(chain_id)
    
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
async def complete_orchestration_step_endpoint(
    chain_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Mark current step as complete and get next"""
    step_result = data.get("step_result", "")
    
    result = complete_orchestration_step(
        chain_id=chain_id,
        result={"result": step_result}
    )
    
    return {"success": True, **result}


@router.get("/orchestrate/{chain_id}/summary")
async def get_orchestration_summary_endpoint(
    chain_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get summary of an orchestration chain"""
    summary = get_orchestration_summary(chain_id)
    
    if not summary:
        raise HTTPException(status_code=404, detail="Chain not found")
    
    return {"success": True, "summary": summary}


@router.get("/orchestrate/patterns")
async def get_orchestration_patterns_endpoint():
    """Get available orchestration patterns"""
    return {
        "success": True,
        "patterns": get_available_patterns()
    }


@router.post("/code-review")
async def code_review_endpoint(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Run automated code review using orchestration"""
    code = data.get("code", "")
    language = data.get("language", "javascript")
    
    if not code:
        raise HTTPException(status_code=400, detail="Code is required")
    
    review = run_code_review(code=code, language=language)
    
    return {"success": True, "review": review}


# ============= Autonomous Agent Endpoints =============

from autonomous_agent import AutonomousAgent, get_code_generation_prompt
from advanced_autonomous_agent import (
    AdvancedAutonomousAgent, 
    init_advanced_agent as init_adv_agent,
    get_advanced_agent
)

# Initialize the autonomous agent (will be properly initialized in server.py)
autonomous_agent = None
_advanced_agent = None

def init_autonomous_agent(ai_service, db):
    global autonomous_agent, _advanced_agent
    autonomous_agent = AutonomousAgent(ai_service, db)
    # Also initialize the advanced agent
    _advanced_agent = init_adv_agent(ai_service, db)


@router.post("/agent/chat")
async def agent_chat(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Main autonomous agent chat endpoint.
    Handles intent classification, question asking, and task execution.
    """
    if autonomous_agent is None:
        raise HTTPException(status_code=500, detail="Autonomous agent not initialized")
    
    message = data.get("message", "")
    session_id = data.get("session_id")
    current_code = data.get("current_code")
    project_id = data.get("project_id")
    
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    result = await autonomous_agent.process_message(
        user_id=current_user["id"],
        message=message,
        session_id=session_id,
        current_code=current_code,
        project_id=project_id
    )
    
    return {"success": True, **result}


@router.post("/agent/execute-step")
async def agent_execute_step(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Execute the next step in the agent's plan.
    Called after user confirms or after AI generates code.
    """
    if autonomous_agent is None:
        raise HTTPException(status_code=500, detail="Autonomous agent not initialized")
    
    session_id = data.get("session_id")
    ai_response = data.get("ai_response")  # Generated code from GPT
    
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID is required")
    
    session = autonomous_agent.sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if ai_response:
        result = await autonomous_agent.generate_code_for_step(session_id, {}, ai_response)
    else:
        result = await autonomous_agent.execute_next_step(session)
    
    return {"success": True, **result}


@router.get("/agent/session/{session_id}")
async def get_agent_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get the status of an agent session"""
    if autonomous_agent is None:
        raise HTTPException(status_code=500, detail="Autonomous agent not initialized")
    
    status = autonomous_agent.get_session_status(session_id)
    
    if "error" in status:
        raise HTTPException(status_code=404, detail=status["error"])
    
    return {"success": True, **status}


@router.post("/agent/reset")
async def reset_agent_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Reset an agent session"""
    if autonomous_agent is None:
        raise HTTPException(status_code=500, detail="Autonomous agent not initialized")
    
    session_id = data.get("session_id")
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID is required")
    
    success = autonomous_agent.reset_session(session_id)
    
    return {"success": success, "message": "Session reset" if success else "Session not found"}


@router.post("/agent/generate-code")
async def agent_generate_code(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Generate code using GPT for the autonomous agent.
    Called by frontend when agent requests code generation.
    """
    template = data.get("template")
    context = data.get("context", {})
    filename = data.get("filename", "code")
    language = data.get("language", "javascript")
    
    # Get the prompt for this template
    prompt = get_code_generation_prompt(template, context)
    
    # Add filename context
    full_prompt = f"""You are an expert code generator. Generate production-ready code for: {filename}

{prompt}

IMPORTANT:
- Generate ONLY the code, no explanations
- Use best practices and modern syntax
- Include helpful comments
- Make the code functional and complete
"""
    
    # Use the AI service to generate code
    try:
        response = await get_ai_response(
            user_id=current_user["id"],
            ai_type="dooski",  # Use the code expert
            message=full_prompt,
            code_context=context.get("current_code", ""),
            session_id=f"agent_gen_{current_user['id']}"
        )
        
        # Extract code from response
        code = response.get("message", "")
        
        # Try to extract code block if present
        code_match = re.search(r'```(?:\w+)?\n([\s\S]*?)```', code)
        if code_match:
            code = code_match.group(1)
        
        return {
            "success": True,
            "code": code,
            "filename": filename,
            "language": language
        }
    except Exception as e:
        logger.error(f"Code generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Code generation failed: {str(e)}")



# ============= Advanced Autonomous Agent Endpoints =============

# Security: Sanitize user input for malicious patterns
def sanitize_agent_input(text: str) -> str:
    """Remove potentially malicious patterns from user input while preserving code"""
    import re
    if not text:
        return ""
    
    # Remove actual script execution attempts
    text = re.sub(r'<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>', '[script removed]', text, flags=re.IGNORECASE)
    text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
    text = re.sub(r'vbscript:', '', text, flags=re.IGNORECASE)
    text = re.sub(r'data:text/html', '', text, flags=re.IGNORECASE)
    
    # Log suspicious patterns but don't remove code
    suspicious = ['eval(', 'document.cookie', 'window.location=', '.innerHTML=']
    for pattern in suspicious:
        if pattern.lower() in text.lower():
            logger.warning(f"Suspicious pattern detected in agent input: {pattern}")
    
    return text

@router.post("/agent/v2/chat")
async def advanced_agent_chat(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Advanced autonomous agent with multi-LLM support and professional workflow.
    
    Features:
    - Thorough clarifying questions
    - Systems design thinking
    - Professional architecture planning
    - Multi-step execution with file creation
    """
    agent = get_advanced_agent()
    if agent is None:
        raise HTTPException(status_code=500, detail="Advanced agent not initialized")
    
    message = data.get("message", "")
    session_id = data.get("session_id")
    current_code = data.get("current_code")
    project_id = data.get("project_id")
    leviathan_token = data.get("leviathan_token")
    
    if not message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    # Sanitize input for security
    message = sanitize_agent_input(message)
    if current_code:
        current_code = sanitize_agent_input(current_code)
    
    result = await agent.process_message(
        user_id=current_user["id"],
        message=message,
        session_id=session_id,
        current_code=current_code,
        project_id=project_id,
        leviathan_token=leviathan_token
    )
    
    return {"success": True, **result}


@router.post("/agent/v2/execute")
async def advanced_agent_execute(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Continue execution of the advanced agent plan.
    Called after each step completes to get the next step.
    """
    agent = get_advanced_agent()
    if agent is None:
        raise HTTPException(status_code=500, detail="Advanced agent not initialized")
    
    session_id = data.get("session_id")
    
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")
    
    session = agent.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    result = await agent._execute_next_step(session)
    return {"success": True, **result}


@router.get("/agent/v2/session/{session_id}")
async def get_advanced_agent_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get status of an advanced agent session"""
    agent = get_advanced_agent()
    if agent is None:
        raise HTTPException(status_code=500, detail="Advanced agent not initialized")
    
    status = agent.get_session_status(session_id)
    
    if "error" in status:
        raise HTTPException(status_code=404, detail=status["error"])
    
    return {"success": True, **status}


@router.post("/agent/v2/reset")
async def reset_advanced_agent_session(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Reset an advanced agent session"""
    agent = get_advanced_agent()
    if agent is None:
        raise HTTPException(status_code=500, detail="Advanced agent not initialized")
    
    session_id = data.get("session_id")
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")
    
    success = agent.reset_session(session_id)
    return {"success": success, "message": "Session reset" if success else "Session not found"}


@router.get("/agent/v2/llm-providers")
async def get_llm_providers():
    """Get available LLM providers and their strengths"""
    from advanced_autonomous_agent import LLM_PROVIDERS
    return {
        "success": True,
        "providers": LLM_PROVIDERS
    }
