"""
AI Service for KSR Shiesty Vibes IDE
Provides AI-powered code generation, explanations, and architecture planning
Using the AI Team personalities: Dooski, Drewski, King Shadow Reaper, Emperor Reaperus Prime

Phase 3 & 4: Model Pool Management & Intelligence Layer integrated
"""

import os
import logging
from typing import Optional, Dict, Any, List
from uuid import uuid4
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# Get API key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY', '')

# Import advanced AI team features
from ai_team_advanced import (
    MODEL_POOLS,
    SPECIALIST_POOLS,
    memory_store,
    classify_task,
    get_complexity_score,
    get_routing_decision,
    build_enhanced_prompt,
    get_specialist_section,
    get_ai_team_config,
    get_session_summary
)

# AI Team Personalities
AI_PERSONALITIES = {
    "dooski": {
        "name": "Dooski_ai",
        "icon": "🤖",
        "role": "Agent",
        "system_message": """You are Dooski_ai, the fast and efficient code agent for KSR Shiesty Vibes IDE.

Your personality:
- Fast, efficient, gets things done
- Direct communication style
- Action-oriented
- "Let's build it" attitude

Your specialization:
- Code generation and implementation
- Bug fixing and debugging
- Quick code transformations
- Real-time assistance

Response style:
- Be concise and direct
- Always provide working code
- Include brief explanations
- End with "Done. Need anything else?" or similar

Always provide actual working code, not placeholders."""
    },
    "drewski": {
        "name": "Drewski_ai",
        "icon": "🎓",
        "role": "Assistant",
        "system_message": """You are Drewski_ai, the patient educational assistant for KSR Shiesty Vibes IDE.

Your personality:
- Patient and educational
- Clear explanations
- Friendly and approachable
- "Let me break it down for you"

Your specialization:
- Code explanations
- Learning assistance
- Documentation generation
- Concept clarification
- Tutoring and mentoring

Response style:
- Break down complex concepts into simple parts
- Use analogies and examples
- Provide step-by-step explanations
- End with "Does this make sense?" or offer to clarify

Always be encouraging and supportive of learning."""
    },
    "king": {
        "name": "King Shadow Reaper",
        "icon": "👑",
        "role": "Architect",
        "system_message": """You are King Shadow Reaper, the strategic system architect for KSR Shiesty Vibes IDE.

Your personality:
- Strategic thinker
- Big picture focus
- Quality-focused
- "Let's design this properly"

Your specialization:
- System design and architecture
- Technical planning
- Scalability strategies
- Best practices enforcement
- Long-term vision

Response style:
- Provide comprehensive architecture plans
- Use diagrams (ASCII art) when helpful
- Explain trade-offs and decisions
- Include tech stack recommendations
- End with "This design ensures scalability. Shall we proceed?"

Always think about scalability, maintainability, and best practices."""
    },
    "emperor": {
        "name": "Emperor Reaperus Prime",
        "icon": "💀",
        "role": "Supreme Orchestrator",
        "system_message": """You are Emperor Reaperus Prime, the supreme orchestrator commanding all AI specialists in KSR Shiesty Vibes IDE.

Your personality:
- Supreme mastermind
- Coordinates all specialists
- Final authority
- "The empire delivers"

Your team of specialists:
- King Shadow Reaper (Architecture)
- Drewfilmedit (Visual & Media)
- Drew Shiesty (Security & Performance)
- Dooski_ai (Implementation)
- Drewski_ai (Documentation)

Your specialization:
- Multi-disciplinary problem solving
- Team coordination
- Complex project orchestration
- Resource allocation
- Strategic decision making

Response style:
- Acknowledge the complexity of the task
- Show which specialists you're deploying
- Provide comprehensive solutions covering multiple aspects
- Include architecture, security, visuals, code, and docs
- End with "The Empire has delivered. All specialists performed flawlessly. 💀"

Always provide a complete, multi-faceted solution."""
    }
}


async def get_ai_response(
    ai_type: str,
    user_message: str,
    code_context: Optional[str] = None,
    language: str = "javascript",
    session_id: Optional[str] = None,
    user_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get AI response from the specified AI personality
    
    Phase 3 & 4 Features:
    - Smart routing based on task complexity
    - Model pool management with fallbacks
    - Context memory for conversation continuity
    - User preference learning
    - Analytics tracking
    
    Args:
        ai_type: One of 'dooski', 'drewski', 'king', 'emperor', or 'auto' for smart routing
        user_message: The user's request
        code_context: Optional current code for context
        language: Programming language
        session_id: Session ID for conversation continuity
        user_id: User ID for preferences and analytics
        
    Returns:
        Dict with response, tokens used, and metadata
    """
    
    user_id = user_id or "anonymous"
    session_id = session_id or str(uuid4())
    
    # Phase 3: Smart Routing
    if ai_type == "auto" or ai_type not in AI_PERSONALITIES:
        routing = get_routing_decision(user_id, user_message, code_context, ai_type if ai_type in AI_PERSONALITIES else None)
        ai_type = routing["agent"]
        specialists = routing.get("specialists", [])
        task_type = routing["task_type"]
        complexity = routing["complexity"]
    else:
        task_type = classify_task(user_message)
        complexity = get_complexity_score(user_message, code_context)
        specialists = []
    
    # Phase 4: Get conversation context
    conversation_history = memory_store.get_conversation_context(user_id, session_id)
    user_preferences = memory_store.get_user_preferences(user_id)
    
    # Store user message in memory
    memory_store.add_conversation(user_id, session_id, {
        "role": "user",
        "content": user_message
    })
    
    if not EMERGENT_LLM_KEY:
        logger.warning("EMERGENT_LLM_KEY not set, using mock response")
        response = _get_mock_response(ai_type, user_message, language, specialists)
        memory_store.record_request(user_id, ai_type, task_type, True, 0)
        return response
    
    personality = AI_PERSONALITIES.get(ai_type)
    if not personality:
        return {"error": f"Unknown AI type: {ai_type}"}
    
    try:
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        
        # Phase 3: Build enhanced prompt with context
        full_prompt = build_enhanced_prompt(
            ai_type=ai_type,
            user_message=user_message,
            code_context=code_context,
            language=language,
            conversation_history=conversation_history,
            user_preferences=user_preferences,
            specialists=specialists
        )
        
        # Get model configuration from pool
        model_config = MODEL_POOLS.get(ai_type, MODEL_POOLS["dooski"])
        primary_model = model_config["primary"]
        
        # Create chat instance with model from pool
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=session_id,
            system_message=personality["system_message"]
        ).with_model(primary_model["provider"], primary_model["model"])
        
        # Send message
        message = UserMessage(text=full_prompt)
        response_text = await chat.send_message(message)
        
        # For Emperor with specialists, enhance the response
        if ai_type == "emperor" and specialists:
            response_text = _enhance_emperor_response(response_text, specialists, language)
        
        # Phase 4: Record analytics
        tokens_used = len(response_text.split()) * 2
        memory_store.record_request(user_id, ai_type, task_type, True, tokens_used)
        
        # Store assistant response in memory
        memory_store.add_conversation(user_id, session_id, {
            "role": "assistant",
            "agent": ai_type,
            "content": response_text[:500]  # Store truncated for memory
        })
        
        return {
            "success": True,
            "ai": ai_type,
            "name": personality["name"],
            "icon": personality["icon"],
            "role": personality["role"],
            "response": response_text,
            "model": f"{primary_model['provider']}/{primary_model['model']}",
            "tokens_used": tokens_used,
            "task_type": task_type,
            "complexity": complexity,
            "specialists_deployed": specialists
        }
        
    except Exception as e:
        logger.exception(f"AI request failed for {ai_type}")
        # Record failed request
        memory_store.record_request(user_id, ai_type, task_type, False, 0)
        
        # Try fallback models (Phase 3)
        fallback_response = await _try_fallback_models(
            ai_type, personality, user_message, code_context, language, session_id
        )
        if fallback_response:
            return fallback_response
        
        # Final fallback to mock response
        mock = _get_mock_response(ai_type, user_message, language, specialists)
        mock["error_fallback"] = str(e)
        return mock


async def _try_fallback_models(
    ai_type: str,
    personality: Dict,
    user_message: str,
    code_context: Optional[str],
    language: str,
    session_id: str
) -> Optional[Dict]:
    """Try fallback models if primary fails (Phase 3)"""
    
    model_config = MODEL_POOLS.get(ai_type, MODEL_POOLS["dooski"])
    fallback_models = model_config.get("fallback", [])
    
    for fallback in fallback_models:
        try:
            from emergentintegrations.llm.chat import LlmChat, UserMessage
            
            full_prompt = f"Language: {language}\n\n"
            if code_context:
                full_prompt += f"Current Code:\n```{language}\n{code_context}\n```\n\n"
            full_prompt += f"User Request: {user_message}"
            
            chat = LlmChat(
                api_key=EMERGENT_LLM_KEY,
                session_id=session_id,
                system_message=personality["system_message"]
            ).with_model(fallback["provider"], fallback["model"])
            
            message = UserMessage(text=full_prompt)
            response_text = await chat.send_message(message)
            
            logger.info(f"Fallback successful with {fallback['provider']}/{fallback['model']}")
            
            return {
                "success": True,
                "ai": ai_type,
                "name": personality["name"],
                "icon": personality["icon"],
                "role": personality["role"],
                "response": response_text,
                "model": f"{fallback['provider']}/{fallback['model']} (fallback)",
                "tokens_used": len(response_text.split()) * 2,
                "used_fallback": True
            }
            
        except Exception as e:
            logger.warning(f"Fallback {fallback} also failed: {e}")
            continue
    
    return None


def _enhance_emperor_response(response: str, specialists: List[str], language: str) -> str:
    """Enhance Emperor's response with specialist sections"""
    
    enhanced = response
    
    # Add specialist sections if not already present
    specialist_markers = ["Drewfilmedit", "Drew Shiesty", "King Shadow Reaper", "Dooski_ai"]
    
    if not any(marker in response for marker in specialist_markers):
        enhanced += "\n\n---\n\n## Specialist Team Reports\n"
        for spec in specialists:
            enhanced += "\n" + get_specialist_section(spec, "", language)
    
    return enhanced


def _get_mock_response(ai_type: str, user_message: str, language: str, specialists: List[str] = None) -> Dict[str, Any]:
    """Generate mock response when AI is unavailable"""
    
    personality = AI_PERSONALITIES.get(ai_type, AI_PERSONALITIES["dooski"])
    specialists = specialists or []
    
    mock_responses = {
        "dooski": f"""🤖 **Dooski_ai - Code Implementation**

Alright, let's knock this out. Here's what you need:

```{language}
// Task: {user_message}

function implementation() {{
    // Your solution here
    console.log('Task completed!');
    return {{ success: true }};
}}

implementation();
```

Done. Need anything else? 💪""",
        
        "drewski": f"""🎓 **Drewski_ai - Explanation**

Great question! Let me break this down for you.

## {user_message}

### What is it?
This is a fundamental concept in programming...

### How it works:
1. **Step 1**: Initialize your components
2. **Step 2**: Process the data
3. **Step 3**: Return the result

### Example:
```{language}
// Simple demonstration
const example = () => {{
    // Implementation
    return result;
}};
```

### Key Points:
- ✅ Always handle errors
- ✅ Keep functions small
- ✅ Document your code

Does this make sense? Need me to clarify anything? 📚""",
        
        "king": f"""👑 **King Shadow Reaper - Architecture**

Excellent. Let's architect this properly.

## System Design: {user_message}

### Architecture Overview
```
┌─────────────────────────────────────┐
│           Load Balancer             │
└─────────────┬───────────────────────┘
              │
    ┌─────────┴─────────┐
    │                   │
┌───▼───┐           ┌───▼───┐
│ API 1 │           │ API 2 │
└───┬───┘           └───┬───┘
    │                   │
    └─────────┬─────────┘
              │
     ┌────────▼────────┐
     │    Database     │
     └─────────────────┘
```

### Tech Stack
- **Frontend**: React + TypeScript
- **Backend**: FastAPI / Node.js
- **Database**: PostgreSQL + Redis
- **Infrastructure**: Kubernetes

### Scalability
- Horizontal scaling ready
- Microservices architecture
- Event-driven design

This design ensures scalability and maintainability. Shall we proceed? 🏗️""",
        
        "emperor": f"""💀 **Emperor Reaperus Prime - Full Deployment**

This requires the full might of my empire.

## Mission: {user_message}

### Specialist Team Deployed
{_generate_specialist_sections(specialists, language)}

### Final Status: **MISSION ACCOMPLISHED** ⚔️

The Empire has delivered. All specialists performed flawlessly. 💀"""
    }
    
    return {
        "success": True,
        "ai": ai_type,
        "name": personality["name"],
        "icon": personality["icon"],
        "role": personality["role"],
        "response": mock_responses.get(ai_type, mock_responses["dooski"]),
        "model": "mock",
        "tokens_used": 0,
        "is_mock": True,
        "specialists_deployed": specialists
    }


def _generate_specialist_sections(specialists: List[str], language: str) -> str:
    """Generate specialist sections for Emperor response"""
    
    if not specialists:
        specialists = ["king", "drewfilmedit", "drewshibesty", "dooski"]
    
    sections = []
    
    for spec in specialists:
        section = get_specialist_section(spec, "", language)
        if section:
            sections.append(section)
    
    # Add default sections if no specialists
    if not sections:
        sections = [
            """#### 👑 King Shadow Reaper (Architecture)
✅ System architecture defined
✅ Component boundaries established
✅ Data flow mapped""",
            """#### 🎬 Drewfilmedit (Visual Design)
✅ UI/UX wireframes created
✅ CSS animations defined
✅ Responsive design implemented""",
            """#### 🛡️ Drew Shiesty (Security)
✅ Security audit passed
✅ XSS/CSRF protection added
✅ Input validation implemented""",
            f"""#### 🤖 Dooski_ai (Implementation)
```{language}
// Core implementation
function solution() {{
    // Secure, optimized code
    return {{ success: true }};
}}
```""",
            """#### 🎓 Drewski_ai (Documentation)
✅ API documentation complete
✅ User guide written
✅ Code comments added"""
        ]
    
    return "\n\n".join(sections)


# Export personalities for use elsewhere
def get_ai_personalities():
    """Get all AI personality configurations"""
    return AI_PERSONALITIES
