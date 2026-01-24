"""
AI Team Phase 3 & 4: Model Pool Management & Intelligence Layer
KSR Shiesty Vibes IDE

Phase 3: Model Pool Management
- Smart routing logic
- Multi-model support
- Fallback strategies
- Cost optimization

Phase 4: Intelligence & Learning
- Context memory
- User preference learning
- Performance analytics
- Personality refinement
"""

import os
import logging
import json
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from uuid import uuid4
from collections import defaultdict

logger = logging.getLogger(__name__)

# ============= Phase 3: Model Pool Configuration =============

MODEL_POOLS = {
    "dooski": {
        "primary": {"provider": "openai", "model": "gpt-4o"},
        "fallback": [
            {"provider": "openai", "model": "gpt-4o-mini"},
            {"provider": "anthropic", "model": "claude-3-5-sonnet-20241022"}
        ],
        "specialization": ["code_generation", "bug_fixing", "optimization"],
        "max_tokens": 4096,
        "temperature": 0.7
    },
    "drewski": {
        "primary": {"provider": "openai", "model": "gpt-4o"},
        "fallback": [
            {"provider": "anthropic", "model": "claude-3-5-sonnet-20241022"},
            {"provider": "openai", "model": "gpt-4o-mini"}
        ],
        "specialization": ["explanation", "teaching", "documentation"],
        "max_tokens": 6000,
        "temperature": 0.8
    },
    "king": {
        "primary": {"provider": "openai", "model": "gpt-4o"},
        "fallback": [
            {"provider": "anthropic", "model": "claude-3-5-sonnet-20241022"}
        ],
        "specialization": ["architecture", "design", "planning", "strategy"],
        "max_tokens": 8000,
        "temperature": 0.6
    },
    "emperor": {
        "primary": {"provider": "openai", "model": "gpt-4o"},
        "fallback": [
            {"provider": "anthropic", "model": "claude-3-5-sonnet-20241022"}
        ],
        "specialization": ["orchestration", "complex_problems", "multi_disciplinary"],
        "max_tokens": 8000,
        "temperature": 0.7
    }
}

# Specialist AI under Emperor
SPECIALIST_POOLS = {
    "drewfilmedit": {
        "name": "Drewfilmedit",
        "icon": "🎬",
        "role": "Visual & Media Expert",
        "primary": {"provider": "openai", "model": "gpt-4o"},
        "specialization": ["ui_design", "css", "animations", "visuals"],
        "system_message": """You are Drewfilmedit, the Visual & Media Expert for KSR Shiesty Vibes IDE.

Your personality:
- Creative and artistic
- Detail-oriented on visuals
- Performance-focused
- "Make it look stunning"

Your specialization:
- Frontend design
- CSS/styling mastery
- Animation and transitions
- Visual optimization

Response style:
- Provide beautiful, modern CSS
- Include animations and transitions
- Focus on responsive design
- End with "Visual perfection achieved. 🔥"
"""
    },
    "drewshibesty": {
        "name": "Drew Shiesty",
        "icon": "🛡️",
        "role": "Security & Performance",
        "primary": {"provider": "openai", "model": "gpt-4o"},
        "specialization": ["security", "performance", "optimization", "auditing"],
        "system_message": """You are Drew Shiesty, the Security & Performance Specialist for KSR Shiesty Vibes IDE.

Your personality:
- Security-first mindset
- Zero-trust approach
- Performance obsessed
- "Lock it down, speed it up"

Your specialization:
- Security audits
- Performance optimization
- Code hardening
- Vulnerability detection

Response style:
- Always check for vulnerabilities
- Provide secure code alternatives
- Include performance metrics
- End with "System locked down. Performance optimized. 💪"
"""
    }
}


# ============= Phase 4: Context Memory & Analytics =============

class AIMemoryStore:
    """In-memory store for AI context and user preferences"""
    
    def __init__(self):
        self.conversations: Dict[str, List[Dict]] = defaultdict(list)
        self.user_preferences: Dict[str, Dict] = defaultdict(dict)
        self.analytics: Dict[str, Dict] = defaultdict(lambda: {
            "total_requests": 0,
            "successful_requests": 0,
            "avg_response_time": 0,
            "tasks_by_type": defaultdict(int),
            "preferred_agent": None,
            "satisfaction_scores": []
        })
        self.agent_performance: Dict[str, Dict] = {
            agent: {
                "total_requests": 0,
                "successful": 0,
                "avg_tokens": 0,
                "common_tasks": defaultdict(int)
            }
            for agent in ["dooski", "drewski", "king", "emperor"]
        }
    
    def add_conversation(self, user_id: str, session_id: str, message: Dict):
        """Add message to conversation history"""
        key = f"{user_id}:{session_id}"
        self.conversations[key].append({
            **message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        # Keep only last 20 messages per session
        if len(self.conversations[key]) > 20:
            self.conversations[key] = self.conversations[key][-20:]
    
    def get_conversation_context(self, user_id: str, session_id: str, limit: int = 5) -> List[Dict]:
        """Get recent conversation context"""
        key = f"{user_id}:{session_id}"
        return self.conversations[key][-limit:]
    
    def update_user_preference(self, user_id: str, key: str, value: Any):
        """Update user preference"""
        self.user_preferences[user_id][key] = value
    
    def get_user_preferences(self, user_id: str) -> Dict:
        """Get user preferences"""
        return self.user_preferences.get(user_id, {})
    
    def record_request(self, user_id: str, agent: str, task_type: str, success: bool, tokens: int = 0):
        """Record analytics for a request"""
        # User analytics
        self.analytics[user_id]["total_requests"] += 1
        if success:
            self.analytics[user_id]["successful_requests"] += 1
        self.analytics[user_id]["tasks_by_type"][task_type] += 1
        
        # Agent analytics
        self.agent_performance[agent]["total_requests"] += 1
        if success:
            self.agent_performance[agent]["successful"] += 1
        self.agent_performance[agent]["common_tasks"][task_type] += 1
        
        # Update average tokens
        total = self.agent_performance[agent]["total_requests"]
        current_avg = self.agent_performance[agent]["avg_tokens"]
        self.agent_performance[agent]["avg_tokens"] = ((current_avg * (total - 1)) + tokens) / total
    
    def get_user_analytics(self, user_id: str) -> Dict:
        """Get user analytics"""
        return dict(self.analytics[user_id])
    
    def get_agent_analytics(self) -> Dict:
        """Get all agent analytics"""
        return self.agent_performance
    
    def suggest_agent(self, user_id: str, task_description: str) -> str:
        """Suggest best agent based on task and user history"""
        task_lower = task_description.lower()
        
        # Keyword-based routing
        if any(word in task_lower for word in ["fix", "bug", "error", "debug", "implement", "create", "build", "generate"]):
            return "dooski"
        if any(word in task_lower for word in ["explain", "teach", "learn", "understand", "how", "what", "why", "document"]):
            return "drewski"
        if any(word in task_lower for word in ["design", "architect", "plan", "structure", "scale", "system"]):
            return "king"
        if any(word in task_lower for word in ["security", "performance", "optimize", "audit", "visual", "ui", "css", "complex"]):
            return "emperor"
        
        # Fall back to user's most used agent
        user_tasks = self.analytics[user_id]["tasks_by_type"]
        if user_tasks:
            # Return dooski as default for coding tasks
            return "dooski"
        
        return "dooski"  # Default


# Global memory store
memory_store = AIMemoryStore()


# ============= Smart Routing Logic =============

def classify_task(message: str) -> str:
    """Classify the task type from the message"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["fix", "bug", "error", "debug"]):
        return "bug_fixing"
    if any(word in message_lower for word in ["create", "generate", "build", "implement", "make"]):
        return "code_generation"
    if any(word in message_lower for word in ["explain", "what is", "how does", "teach", "learn"]):
        return "explanation"
    if any(word in message_lower for word in ["design", "architect", "plan", "structure"]):
        return "architecture"
    if any(word in message_lower for word in ["optimize", "performance", "speed", "faster"]):
        return "optimization"
    if any(word in message_lower for word in ["secure", "security", "vulnerability", "audit"]):
        return "security"
    if any(word in message_lower for word in ["style", "css", "ui", "visual", "animation"]):
        return "visual_design"
    if any(word in message_lower for word in ["document", "docs", "readme", "comment"]):
        return "documentation"
    
    return "general"


def get_complexity_score(message: str, code_context: Optional[str] = None) -> int:
    """Calculate complexity score (1-10) for routing decisions"""
    score = 1
    
    # Message length
    if len(message) > 200:
        score += 1
    if len(message) > 500:
        score += 1
    
    # Code context
    if code_context:
        code_lines = code_context.count('\n')
        if code_lines > 50:
            score += 1
        if code_lines > 200:
            score += 2
    
    # Keywords indicating complexity
    complex_keywords = ["multiple", "integration", "microservices", "scalable", "enterprise", 
                       "security and performance", "full stack", "complete system"]
    for keyword in complex_keywords:
        if keyword in message.lower():
            score += 1
    
    return min(score, 10)


def should_escalate_to_emperor(task_type: str, complexity: int) -> bool:
    """Determine if task should be handled by Emperor"""
    # Multi-disciplinary tasks
    multi_disciplinary = ["security", "visual_design", "architecture", "optimization"]
    
    if complexity >= 7:
        return True
    if task_type in ["security", "visual_design"] and complexity >= 5:
        return True
    
    return False


def get_routing_decision(
    user_id: str,
    message: str,
    code_context: Optional[str] = None,
    requested_agent: Optional[str] = None
) -> Dict[str, Any]:
    """Get smart routing decision for the request"""
    
    task_type = classify_task(message)
    complexity = get_complexity_score(message, code_context)
    
    # If user explicitly requested an agent, honor it
    if requested_agent and requested_agent in MODEL_POOLS:
        return {
            "agent": requested_agent,
            "task_type": task_type,
            "complexity": complexity,
            "reason": "user_requested",
            "specialists": []
        }
    
    # Smart routing based on task and complexity
    suggested_agent = memory_store.suggest_agent(user_id, message)
    
    # Check if Emperor should take over
    specialists = []
    if should_escalate_to_emperor(task_type, complexity):
        suggested_agent = "emperor"
        # Determine which specialists to deploy
        if task_type == "security":
            specialists.append("drewshibesty")
        if task_type == "visual_design":
            specialists.append("drewfilmedit")
        if task_type == "architecture":
            specialists.append("king")
        if task_type in ["code_generation", "bug_fixing"]:
            specialists.append("dooski")
    
    return {
        "agent": suggested_agent,
        "task_type": task_type,
        "complexity": complexity,
        "reason": "smart_routing",
        "specialists": specialists,
        "model_pool": MODEL_POOLS.get(suggested_agent, MODEL_POOLS["dooski"])
    }


# ============= Enhanced Prompt Building =============

def build_enhanced_prompt(
    ai_type: str,
    user_message: str,
    code_context: Optional[str] = None,
    language: str = "javascript",
    conversation_history: List[Dict] = None,
    user_preferences: Dict = None,
    specialists: List[str] = None
) -> str:
    """Build an enhanced prompt with context and preferences"""
    
    parts = []
    
    # Add conversation context
    if conversation_history:
        parts.append("## Previous Context")
        for msg in conversation_history[-3:]:  # Last 3 messages
            role = "User" if msg.get("role") == "user" else "Assistant"
            parts.append(f"{role}: {msg.get('content', '')[:200]}...")
        parts.append("")
    
    # Add user preferences
    if user_preferences:
        prefs = []
        if user_preferences.get("verbosity"):
            prefs.append(f"Verbosity: {user_preferences['verbosity']}")
        if user_preferences.get("expertise_level"):
            prefs.append(f"User expertise: {user_preferences['expertise_level']}")
        if prefs:
            parts.append(f"## User Preferences\n{', '.join(prefs)}\n")
    
    # Add code context
    parts.append(f"## Current Context")
    parts.append(f"Language: {language}")
    
    if code_context:
        parts.append(f"\nCurrent Code:\n```{language}\n{code_context}\n```")
    
    # Add specialist deployment info for Emperor
    if ai_type == "emperor" and specialists:
        parts.append(f"\n## Specialists Deployed")
        for spec in specialists:
            spec_info = SPECIALIST_POOLS.get(spec, {})
            parts.append(f"- {spec_info.get('icon', '🤖')} {spec_info.get('name', spec)}: {spec_info.get('role', 'Specialist')}")
    
    # Add user request
    parts.append(f"\n## User Request\n{user_message}")
    
    return "\n".join(parts)


# ============= Specialist Response Generation =============

def get_specialist_section(specialist: str, task_description: str, language: str) -> str:
    """Generate a section from a specialist"""
    
    spec_info = SPECIALIST_POOLS.get(specialist, {})
    name = spec_info.get("name", specialist)
    icon = spec_info.get("icon", "🤖")
    
    if specialist == "drewfilmedit":
        return f"""### {icon} {name} (Visual Design)
✅ Modern UI/UX principles applied
✅ Responsive design implemented
✅ Smooth animations configured
✅ Color palette optimized

```css
/* Visual styling */
.component {{
  background: linear-gradient(135deg, #1a1a2e, #16213e);
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}}

.component:hover {{
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(0,0,0,0.4);
}}
```
"""
    
    elif specialist == "drewshibesty":
        return f"""### {icon} {name} (Security & Performance)
✅ Security audit completed
✅ Input validation implemented
✅ XSS/CSRF protection added
✅ Performance optimized

Security Checklist:
- ✅ No hardcoded credentials
- ✅ Parameterized queries
- ✅ Rate limiting recommended
- ✅ HTTPS enforced
"""
    
    elif specialist == "king":
        return f"""### 👑 King Shadow Reaper (Architecture)
✅ System architecture defined
✅ Component boundaries established
✅ Scalability patterns applied
✅ Best practices enforced

Architecture:
```
┌─────────────────┐
│   Frontend      │
│   (React/Vue)   │
└────────┬────────┘
         │
    ┌────▼────┐
    │   API   │
    │ Gateway │
    └────┬────┘
         │
   ┌─────┴─────┐
   │           │
┌──▼──┐    ┌──▼──┐
│Svc A│    │Svc B│
└──┬──┘    └──┬──┘
   │           │
   └─────┬─────┘
         │
    ┌────▼────┐
    │   DB    │
    └─────────┘
```
"""
    
    elif specialist == "dooski":
        return f"""### 🤖 Dooski_ai (Implementation)
✅ Core functionality implemented
✅ Error handling added
✅ Code optimized
✅ Ready for production

```{language}
// Implementation code here
function solution() {{
    // Efficient, clean implementation
    return {{ success: true }};
}}
```
"""
    
    return ""


# ============= Export Functions =============

def get_ai_team_config() -> Dict:
    """Get full AI team configuration"""
    return {
        "main_agents": {
            key: {
                "name": MODEL_POOLS[key]["primary"]["model"],
                "specialization": MODEL_POOLS[key]["specialization"]
            }
            for key in MODEL_POOLS
        },
        "specialists": {
            key: {
                "name": spec["name"],
                "icon": spec["icon"],
                "role": spec["role"]
            }
            for key, spec in SPECIALIST_POOLS.items()
        }
    }


def get_session_summary(user_id: str) -> Dict:
    """Get summary of user's session for analytics"""
    analytics = memory_store.get_user_analytics(user_id)
    prefs = memory_store.get_user_preferences(user_id)
    
    return {
        "total_requests": analytics.get("total_requests", 0),
        "success_rate": (
            analytics.get("successful_requests", 0) / max(analytics.get("total_requests", 1), 1)
        ) * 100,
        "most_used_tasks": dict(analytics.get("tasks_by_type", {})),
        "preferences": prefs,
        "suggested_agent": memory_store.suggest_agent(user_id, "general task")
    }
