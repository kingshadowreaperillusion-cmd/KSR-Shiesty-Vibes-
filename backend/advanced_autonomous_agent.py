"""
Advanced Autonomous Agent System - KSR Shiesty Vibes IDE
Multi-LLM Professional Coding Agent

Features:
- Multi-LLM Integration (GPT, Claude, Gemini, Perplexity, Meta AI, Copilot via Leviathan)
- Systems Design Thinking - Understands app interconnections
- Thorough Clarifying Questions - Professional discovery process
- 20-Year Experienced Developer Approach
- Real Code Generation with File Creation
"""

import logging
import json
import re
import os
import uuid
from typing import Optional, Dict, Any, List, Callable
from datetime import datetime, timezone
from enum import Enum

logger = logging.getLogger(__name__)


class AgentPhase(Enum):
    """Agent workflow phases"""
    DISCOVERY = "discovery"           # Understanding what user wants
    CLARIFICATION = "clarification"   # Asking detailed questions
    ARCHITECTURE = "architecture"     # Systems design planning
    PLANNING = "planning"             # Detailed implementation plan
    CONFIRMATION = "confirmation"     # User confirms before execution
    EXECUTION = "execution"           # Writing code and creating files
    REVIEW = "review"                 # Self-review and improvements
    COMPLETE = "complete"             # Done


class QuestionCategory(Enum):
    """Categories of clarifying questions"""
    PROJECT_TYPE = "project_type"
    FUNCTIONALITY = "functionality"
    TECH_STACK = "tech_stack"
    DATA_MODEL = "data_model"
    UI_PREFERENCES = "ui_preferences"
    INTEGRATIONS = "integrations"
    SCALE_PERFORMANCE = "scale_performance"
    USER_PREFERENCE = "user_preference"


# Professional clarifying questions organized by category
CLARIFYING_QUESTIONS = {
    QuestionCategory.PROJECT_TYPE: [
        {
            "id": "app_type",
            "question": "What type of application are we building?",
            "options": [
                "Web Application (Frontend + Backend)",
                "Single Page App (React/Vue/Angular)",
                "API/Backend Service",
                "CLI Tool / Script",
                "Game / Interactive Experience",
                "Data Processing / Analysis Tool",
                "Mobile-First Web App",
                "Let the agent decide based on requirements"
            ],
            "importance": "high"
        },
        {
            "id": "project_scope",
            "question": "What's the scope of this project?",
            "options": [
                "Quick prototype / MVP",
                "Production-ready application",
                "Part of a larger system",
                "Learning / Educational project"
            ],
            "importance": "high"
        }
    ],
    QuestionCategory.FUNCTIONALITY: [
        {
            "id": "core_features",
            "question": "What are the must-have core features? (You can describe in detail)",
            "type": "open_ended",
            "importance": "critical"
        },
        {
            "id": "user_interactions",
            "question": "How will users interact with this? What's the main user flow?",
            "type": "open_ended",
            "importance": "high"
        }
    ],
    QuestionCategory.TECH_STACK: [
        {
            "id": "frontend_preference",
            "question": "Frontend technology preference?",
            "options": [
                "Vanilla HTML/CSS/JS (simple, no framework)",
                "React (component-based, popular)",
                "Vue (lightweight, approachable)",
                "Svelte (compiled, fast)",
                "No frontend (backend only)",
                "Let the agent choose best fit"
            ],
            "importance": "medium"
        },
        {
            "id": "backend_preference",
            "question": "Backend technology preference?",
            "options": [
                "Python (FastAPI/Flask)",
                "Node.js (Express)",
                "No backend needed",
                "Let the agent choose"
            ],
            "importance": "medium"
        },
        {
            "id": "styling_preference",
            "question": "Styling approach?",
            "options": [
                "Tailwind CSS (utility-first)",
                "Plain CSS (custom styles)",
                "CSS-in-JS (styled-components)",
                "Bootstrap/Material UI",
                "Minimal styling",
                "Let the agent decide"
            ],
            "importance": "low"
        }
    ],
    QuestionCategory.DATA_MODEL: [
        {
            "id": "data_storage",
            "question": "Does this need to store/persist data?",
            "options": [
                "Yes, needs a database",
                "Local storage / browser storage is fine",
                "In-memory only (no persistence)",
                "Let the agent decide"
            ],
            "importance": "medium"
        },
        {
            "id": "data_entities",
            "question": "What are the main data entities/objects? (e.g., Users, Products, Posts)",
            "type": "open_ended",
            "importance": "medium"
        }
    ],
    QuestionCategory.UI_PREFERENCES: [
        {
            "id": "design_style",
            "question": "Visual design preference?",
            "options": [
                "Modern/Minimal (clean, lots of whitespace)",
                "Dark theme (developer-friendly)",
                "Colorful/Vibrant",
                "Professional/Corporate",
                "Retro/Nostalgic",
                "Let the agent decide"
            ],
            "importance": "low"
        }
    ],
    QuestionCategory.INTEGRATIONS: [
        {
            "id": "external_apis",
            "question": "Any external APIs or services to integrate?",
            "type": "open_ended",
            "examples": "e.g., payment processing, AI services, social auth, maps",
            "importance": "medium"
        },
        {
            "id": "existing_systems",
            "question": "Does this need to connect to any of your existing apps/systems?",
            "type": "open_ended",
            "importance": "high"
        }
    ],
    QuestionCategory.USER_PREFERENCE: [
        {
            "id": "code_style",
            "question": "Code style preference?",
            "options": [
                "Heavily commented (educational)",
                "Clean with minimal comments (professional)",
                "TypeScript for type safety",
                "Let the agent decide"
            ],
            "importance": "low"
        },
        {
            "id": "file_structure",
            "question": "File organization preference?",
            "options": [
                "Feature-based (group by feature)",
                "Type-based (group by file type)",
                "Simple (minimal folders)",
                "Let the agent decide based on project size"
            ],
            "importance": "low"
        }
    ]
}


# LLM Provider configurations
LLM_PROVIDERS = {
    "gpt": {
        "name": "ChatGPT",
        "strengths": ["code generation", "problem solving", "explanations"],
        "best_for": ["complex logic", "API design", "debugging"]
    },
    "claude": {
        "name": "Claude",
        "strengths": ["analysis", "writing", "safety"],
        "best_for": ["code review", "documentation", "architecture"]
    },
    "gemini": {
        "name": "Gemini",
        "strengths": ["multimodal", "fast", "research"],
        "best_for": ["quick tasks", "data analysis", "search-related"]
    },
    "perplexity": {
        "name": "Perplexity",
        "strengths": ["research", "citations", "current info"],
        "best_for": ["best practices lookup", "library recommendations"]
    },
    "copilot": {
        "name": "GitHub Copilot",
        "strengths": ["code completion", "patterns", "boilerplate"],
        "best_for": ["code scaffolding", "common patterns"]
    },
    "leviathan": {
        "name": "Leviathan OS",
        "strengths": ["custom", "integrated", "specialized"],
        "best_for": ["custom workflows", "system integration"]
    }
}


class AdvancedAutonomousAgent:
    """
    Professional-grade autonomous coding agent with multi-LLM support
    and systems design thinking capability.
    """
    
    def __init__(self, ai_service_func: Callable, db):
        """
        Initialize the advanced autonomous agent.
        
        Args:
            ai_service_func: Function to call AI services
            db: MongoDB database instance
        """
        self.ai_service = ai_service_func
        self.db = db
        self.sessions: Dict[str, Dict] = {}
        self.projects_collection = db.projects
        self.agent_sessions_collection = db.agent_sessions
        
        # Import project memory service
        try:
            from project_memory_service import get_project_memory
            self.memory_service = get_project_memory()
        except:
            self.memory_service = None
        
    def create_session(self, user_id: str) -> Dict:
        """Create a new agent session with professional workflow"""
        session_id = f"agent_{uuid.uuid4().hex[:12]}"
        
        session = {
            "id": session_id,
            "user_id": user_id,
            "phase": AgentPhase.DISCOVERY.value,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
            
            # Discovery & Requirements
            "original_request": None,
            "intent_analysis": None,
            
            # Clarification
            "questions_asked": [],
            "questions_remaining": [],
            "answers": {},
            "skip_remaining_questions": False,
            
            # Architecture
            "system_design": None,
            "tech_stack": {},
            "data_model": None,
            "api_design": None,
            
            # Planning
            "execution_plan": [],
            "current_step": 0,
            "files_to_create": [],
            
            # Execution
            "project_id": None,
            "files_created": [],
            "code_generated": {},
            
            # Context
            "conversation_history": [],
            "llm_calls": [],
            "errors": []
        }
        
        self.sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[Dict]:
        """Get existing session"""
        return self.sessions.get(session_id)
    
    async def process_message(
        self,
        user_id: str,
        message: str,
        session_id: str = None,
        current_code: str = None,
        project_id: str = None,
        leviathan_token: str = None
    ) -> Dict[str, Any]:
        """
        Main entry point - process user message through the workflow.
        """
        # Get or create session
        if session_id:
            session = self.get_session(session_id)
        else:
            session = None
            
        if not session:
            session = self.create_session(user_id)
            
        session["updated_at"] = datetime.now(timezone.utc).isoformat()
        session["leviathan_token"] = leviathan_token
        
        if project_id:
            session["project_id"] = project_id
        if current_code:
            session["current_code"] = current_code
            
        # Add to conversation history
        session["conversation_history"].append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Route to appropriate phase handler
        phase = AgentPhase(session["phase"])
        
        if phase == AgentPhase.DISCOVERY:
            return await self._handle_discovery(session, message)
        elif phase == AgentPhase.CLARIFICATION:
            return await self._handle_clarification(session, message)
        elif phase == AgentPhase.ARCHITECTURE:
            return await self._handle_architecture(session, message)
        elif phase == AgentPhase.PLANNING:
            return await self._handle_planning(session, message)
        elif phase == AgentPhase.CONFIRMATION:
            return await self._handle_confirmation(session, message)
        elif phase == AgentPhase.EXECUTION:
            return await self._handle_execution(session, message)
        elif phase == AgentPhase.REVIEW:
            return await self._handle_review(session, message)
        else:
            return await self._handle_discovery(session, message)
    
    async def _handle_discovery(self, session: Dict, message: str) -> Dict[str, Any]:
        """
        Phase 1: Discovery - Understand what the user wants to build
        """
        session["original_request"] = message
        
        # Fetch project history context for systems thinking
        project_context = {}
        if self.memory_service:
            try:
                project_context = await self.memory_service.get_context_for_agent(
                    user_id=session["user_id"],
                    current_intent=message
                )
                session["project_history_context"] = project_context
                logger.info(f"Loaded context: {project_context.get('total_projects', 0)} past projects")
            except Exception as e:
                logger.error(f"Failed to load project context: {e}")
        
        # Build context string for AI
        history_context = ""
        if project_context.get("recent_projects"):
            history_context = "\n\nUSER'S PAST PROJECTS:\n"
            for proj in project_context.get("recent_projects", [])[:5]:
                history_context += f"- {proj.get('project_name', 'Unknown')}: {proj.get('description', '')}\n"
            
            if project_context.get("suggested_connections"):
                history_context += "\nPOTENTIAL CONNECTIONS:\n"
                for conn in project_context.get("suggested_connections", []):
                    history_context += f"- {conn}\n"
        
        # Analyze intent using AI
        intent_prompt = f"""You are a senior software architect with 20 years of experience.
Analyze this project request and extract key information.

User Request: "{message}"
{history_context}

Provide a JSON response with:
{{
    "project_type": "web_app|api|cli|game|data_tool|mobile_web|other",
    "complexity": "simple|moderate|complex|enterprise",
    "key_features": ["list", "of", "features"],
    "technologies_mentioned": ["any", "specific", "tech"],
    "ambiguities": ["things", "that", "need", "clarification"],
    "estimated_files": 5,
    "needs_clarification": true/false,
    "summary": "Brief summary of what user wants",
    "potential_integrations": ["with", "existing", "projects"]
}}

Consider how this project might integrate with the user's existing apps.
Be thorough but practical. Focus on what's actually needed."""

        try:
            intent_response = await self.ai_service(
                user_id=session["user_id"],
                ai_type="king",  # Use the architect for analysis
                user_message=intent_prompt,
                session_id=f"{session['id']}_intent"
            )
            
            # Response can have 'message' or 'response' key
            intent_text = intent_response.get("message") or intent_response.get("response", "")
            intent_json = self._extract_json(intent_text)
            
            if intent_json:
                session["intent_analysis"] = intent_json
            else:
                # Fallback intent
                session["intent_analysis"] = {
                    "project_type": "web_app",
                    "complexity": "moderate",
                    "key_features": [message],
                    "needs_clarification": True,
                    "summary": message
                }
                
        except Exception as e:
            logger.error(f"Intent analysis failed: {e}")
            session["intent_analysis"] = {
                "project_type": "web_app",
                "complexity": "moderate",
                "needs_clarification": True,
                "summary": message
            }
        
        # Prepare clarifying questions based on intent
        questions = self._select_relevant_questions(session)
        session["questions_remaining"] = questions
        
        # Move to clarification phase
        session["phase"] = AgentPhase.CLARIFICATION.value
        
        # Send first response with analysis and first question
        response_message = self._format_discovery_response(session)
        
        session["conversation_history"].append({
            "role": "agent",
            "content": response_message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return {
            "success": True,
            "session_id": session["id"],
            "phase": session["phase"],
            "message": response_message,
            "intent_analysis": session["intent_analysis"],
            "action": "clarification_needed",
            "question": session["questions_remaining"][0] if session["questions_remaining"] else None,
            "total_questions": len(session["questions_remaining"]),
            "can_skip": True
        }
    
    async def _handle_clarification(self, session: Dict, message: str) -> Dict[str, Any]:
        """
        Phase 2: Clarification - Ask detailed questions
        """
        # Check for skip command
        skip_keywords = ["skip", "let the agent decide", "you decide", "just build it", "go ahead", "proceed"]
        if any(kw in message.lower() for kw in skip_keywords):
            session["skip_remaining_questions"] = True
            session["phase"] = AgentPhase.ARCHITECTURE.value
            return await self._handle_architecture(session, "Generate architecture based on current info")
        
        # Store the answer
        if session["questions_remaining"]:
            current_question = session["questions_remaining"][0]
            session["answers"][current_question.get("id", f"q_{len(session['answers'])}")] = message
            session["questions_asked"].append(current_question)
            session["questions_remaining"].pop(0)
        
        # Check if we have more questions
        if session["questions_remaining"]:
            next_question = session["questions_remaining"][0]
            
            # Generate contextual follow-up
            follow_up = self._generate_question_context(session, next_question)
            
            session["conversation_history"].append({
                "role": "agent",
                "content": follow_up,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            
            return {
                "success": True,
                "session_id": session["id"],
                "phase": session["phase"],
                "message": follow_up,
                "action": "ask_question",
                "question": next_question,
                "questions_answered": len(session["questions_asked"]),
                "questions_remaining": len(session["questions_remaining"]),
                "can_skip": True,
                "answers_so_far": session["answers"]
            }
        else:
            # All questions answered - move to architecture
            session["phase"] = AgentPhase.ARCHITECTURE.value
            return await self._handle_architecture(session, "Generate architecture based on answers")
    
    async def _handle_architecture(self, session: Dict, message: str) -> Dict[str, Any]:
        """
        Phase 3: Architecture - Design the system like a senior engineer
        """
        # Build comprehensive context from all gathered info
        context = self._build_architecture_context(session)
        
        architecture_prompt = f"""You are a principal software architect with 20 years of experience.
Design a professional architecture for this project.

PROJECT CONTEXT:
{json.dumps(context, indent=2)}

Create a comprehensive system design as JSON:
{{
    "project_name": "suggested_name",
    "architecture_type": "monolith|microservices|serverless|static",
    "tech_stack": {{
        "frontend": {{"framework": "...", "styling": "...", "state_management": "..."}},
        "backend": {{"language": "...", "framework": "...", "database": "..."}},
        "deployment": "..."
    }},
    "file_structure": [
        {{"path": "src/index.html", "purpose": "Main entry point"}},
        ...
    ],
    "data_model": {{
        "entities": [{{"name": "...", "fields": [...], "relationships": [...]}}]
    }},
    "api_endpoints": [
        {{"method": "GET", "path": "/api/...", "purpose": "..."}},
        ...
    ],
    "key_components": [
        {{"name": "...", "responsibility": "...", "dependencies": [...]}}
    ],
    "implementation_order": ["file1", "file2", ...],
    "estimated_loc": 500,
    "considerations": ["security", "performance", "scalability notes"]
}}

Be practical and professional. Use industry best practices.
Consider how this might integrate with other systems in a larger ecosystem."""

        try:
            arch_response = await self.ai_service(
                user_id=session["user_id"],
                ai_type="king",  # Architect agent
                user_message=architecture_prompt,
                session_id=f"{session['id']}_arch"
            )
            
            # Response can have 'message' or 'response' key
            arch_text = arch_response.get("message") or arch_response.get("response", "")
            arch_json = self._extract_json(arch_text)
            
            if arch_json:
                session["system_design"] = arch_json
                session["tech_stack"] = arch_json.get("tech_stack", {})
                session["data_model"] = arch_json.get("data_model", {})
                session["api_design"] = arch_json.get("api_endpoints", [])
                session["files_to_create"] = arch_json.get("file_structure", [])
            else:
                # Fallback design
                session["system_design"] = self._generate_fallback_architecture(session)
                
        except Exception as e:
            logger.error(f"Architecture generation failed: {e}")
            session["system_design"] = self._generate_fallback_architecture(session)
        
        # Move to planning phase
        session["phase"] = AgentPhase.PLANNING.value
        
        # Format architecture response
        arch_message = self._format_architecture_response(session)
        
        session["conversation_history"].append({
            "role": "agent",
            "content": arch_message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return {
            "success": True,
            "session_id": session["id"],
            "phase": session["phase"],
            "message": arch_message,
            "action": "architecture_ready",
            "system_design": session["system_design"],
            "tech_stack": session["tech_stack"],
            "files_planned": len(session.get("files_to_create", [])),
            "next_step": "Review the architecture and say 'proceed' to continue, or provide feedback"
        }
    
    async def _handle_planning(self, session: Dict, message: str) -> Dict[str, Any]:
        """
        Phase 4: Planning - Create detailed execution plan
        """
        # Check for modifications
        if any(word in message.lower() for word in ["change", "modify", "different", "instead", "actually"]):
            # User wants modifications - go back to architecture
            session["phase"] = AgentPhase.ARCHITECTURE.value
            return await self._handle_architecture(session, message)
        
        # Generate execution plan
        files_to_create = session.get("files_to_create", [])
        if not files_to_create and session.get("system_design"):
            files_to_create = session["system_design"].get("file_structure", [])
        
        execution_plan = []
        
        # Step 1: Create project
        execution_plan.append({
            "step": 1,
            "action": "create_project",
            "description": f"Create new project: {session.get('system_design', {}).get('project_name', 'new_project')}",
            "data": {
                "name": session.get("system_design", {}).get("project_name", "new_project"),
                "language": self._determine_primary_language(session),
                "description": session.get("intent_analysis", {}).get("summary", "")
            },
            "status": "pending"
        })
        
        # Steps for each file
        implementation_order = session.get("system_design", {}).get("implementation_order", [])
        ordered_files = self._order_files_for_creation(files_to_create, implementation_order)
        
        for i, file_info in enumerate(ordered_files):
            execution_plan.append({
                "step": i + 2,
                "action": "generate_and_create_file",
                "description": f"Create {file_info.get('path', file_info.get('name', 'file'))}",
                "data": {
                    "path": file_info.get("path", file_info.get("name")),
                    "purpose": file_info.get("purpose", ""),
                    "dependencies": file_info.get("dependencies", [])
                },
                "status": "pending"
            })
        
        # Final step: Review
        execution_plan.append({
            "step": len(execution_plan) + 1,
            "action": "complete",
            "description": "Project complete! Review and test your code.",
            "status": "pending"
        })
        
        session["execution_plan"] = execution_plan
        session["phase"] = AgentPhase.CONFIRMATION.value
        
        plan_message = self._format_plan_response(session)
        
        session["conversation_history"].append({
            "role": "agent",
            "content": plan_message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        return {
            "success": True,
            "session_id": session["id"],
            "phase": session["phase"],
            "message": plan_message,
            "action": "plan_ready",
            "execution_plan": execution_plan,
            "total_steps": len(execution_plan),
            "ready_to_execute": True,
            "prompt": "Say 'execute', 'go', or 'start' to begin building, or provide feedback to adjust the plan."
        }
    
    async def _handle_confirmation(self, session: Dict, message: str) -> Dict[str, Any]:
        """
        Phase 5: Confirmation - User confirms before execution
        """
        execute_keywords = ["execute", "go", "start", "build", "proceed", "yes", "do it", "let's go"]
        cancel_keywords = ["cancel", "stop", "no", "abort", "wait"]
        
        if any(kw in message.lower() for kw in execute_keywords):
            session["phase"] = AgentPhase.EXECUTION.value
            return await self._execute_next_step(session)
        elif any(kw in message.lower() for kw in cancel_keywords):
            session["phase"] = AgentPhase.PLANNING.value
            return {
                "success": True,
                "session_id": session["id"],
                "phase": session["phase"],
                "message": "No problem! What would you like to change? I can adjust the architecture, tech stack, or files.",
                "action": "awaiting_feedback"
            }
        else:
            # Treat as feedback
            session["phase"] = AgentPhase.ARCHITECTURE.value
            return await self._handle_architecture(session, message)
    
    async def _handle_execution(self, session: Dict, message: str) -> Dict[str, Any]:
        """
        Phase 6: Execution - Actually create project and files
        """
        return await self._execute_next_step(session)
    
    async def _execute_next_step(self, session: Dict) -> Dict[str, Any]:
        """Execute the next step in the plan"""
        plan = session.get("execution_plan", [])
        current_step = session.get("current_step", 0)
        
        if current_step >= len(plan):
            session["phase"] = AgentPhase.COMPLETE.value
            return {
                "success": True,
                "session_id": session["id"],
                "phase": session["phase"],
                "message": "🎉 Project complete! All files have been created. You can now run and edit your code.",
                "action": "complete",
                "files_created": session.get("files_created", []),
                "project_id": session.get("project_id")
            }
        
        step = plan[current_step]
        step["status"] = "running"
        
        result = {
            "success": True,
            "session_id": session["id"],
            "phase": session["phase"],
            "step": current_step + 1,
            "total_steps": len(plan),
            "action": step["action"],
            "description": step["description"]
        }
        
        if step["action"] == "create_project":
            result["project_data"] = step["data"]
            result["message"] = f"📁 Creating project: {step['data'].get('name')}"
            result["needs_project_creation"] = True
            
        elif step["action"] == "generate_and_create_file":
            # Generate code for this file
            file_path = step["data"].get("path", "")
            file_purpose = step["data"].get("purpose", "")
            
            code = await self._generate_file_code(session, file_path, file_purpose)
            
            session["code_generated"][file_path] = code
            session["files_created"].append(file_path)
            
            result["file_data"] = {
                "path": file_path,
                "code": code,
                "purpose": file_purpose
            }
            result["message"] = f"📝 Generated: {file_path}"
            result["needs_file_creation"] = True
            result["generated_code"] = code
            
        elif step["action"] == "complete":
            result["message"] = "✅ " + step["description"]
            result["files_created"] = session.get("files_created", [])
        
        step["status"] = "complete"
        session["current_step"] = current_step + 1
        
        # Check if there are more steps
        if session["current_step"] < len(plan):
            result["has_more_steps"] = True
            result["next_step_preview"] = plan[session["current_step"]].get("description", "")
        else:
            result["has_more_steps"] = False
            session["phase"] = AgentPhase.COMPLETE.value
        
        return result
    
    async def _generate_file_code(self, session: Dict, file_path: str, purpose: str) -> str:
        """Generate production-quality code for a file"""
        
        # Build context for code generation
        context = {
            "project_name": session.get("system_design", {}).get("project_name", "project"),
            "tech_stack": session.get("tech_stack", {}),
            "data_model": session.get("data_model", {}),
            "api_design": session.get("api_design", []),
            "original_request": session.get("original_request", ""),
            "answers": session.get("answers", {}),
            "files_created": session.get("files_created", []),
            "existing_code": session.get("code_generated", {})
        }
        
        # Determine file type and language
        file_ext = file_path.split(".")[-1] if "." in file_path else "js"
        language_map = {
            "js": "JavaScript",
            "jsx": "React JSX",
            "ts": "TypeScript",
            "tsx": "React TypeScript",
            "py": "Python",
            "html": "HTML",
            "css": "CSS",
            "json": "JSON",
            "md": "Markdown"
        }
        language = language_map.get(file_ext, "JavaScript")
        
        code_prompt = f"""You are an expert {language} developer with 20 years of experience.
Generate production-ready code for: {file_path}

FILE PURPOSE: {purpose}

PROJECT CONTEXT:
- Project: {context['project_name']}
- Original Request: {context['original_request']}
- Tech Stack: {json.dumps(context['tech_stack'], indent=2)}
- Data Model: {json.dumps(context['data_model'], indent=2)}

USER PREFERENCES FROM Q&A:
{json.dumps(context['answers'], indent=2)}

ALREADY CREATED FILES:
{json.dumps(list(context['existing_code'].keys()), indent=2)}

REQUIREMENTS:
1. Write clean, professional, production-ready code
2. Follow best practices and modern patterns for {language}
3. Include appropriate error handling
4. Add helpful but concise comments
5. Make the code functional and complete
6. Ensure consistency with other files in the project

OUTPUT ONLY THE CODE. No explanations before or after.
If it's a config file (JSON, etc), output valid syntax."""

        try:
            response = await self.ai_service(
                user_id=session["user_id"],
                ai_type="dooski",  # Code expert
                user_message=code_prompt,
                session_id=f"{session['id']}_code_{file_path.replace('/', '_')}"
            )
            
            # Response can have 'message' or 'response' key depending on the AI service
            code = response.get("message") or response.get("response", "")
            
            # Extract code from markdown blocks if present
            code_match = re.search(r'```(?:\w+)?\n([\s\S]*?)```', code)
            if code_match:
                code = code_match.group(1)
            
            # Clean up
            code = code.strip()
            
            return code
            
        except Exception as e:
            logger.error(f"Code generation failed for {file_path}: {e}")
            return f"// Error generating code: {str(e)}\n// Please regenerate this file"
    
    async def _handle_review(self, session: Dict, message: str) -> Dict[str, Any]:
        """Phase 7: Review - Self-review and improvements"""
        # This phase can be used for code review and improvements
        pass
    
    # Helper methods
    
    def _select_relevant_questions(self, session: Dict) -> List[Dict]:
        """Select relevant questions based on intent analysis"""
        intent = session.get("intent_analysis", {})
        project_type = intent.get("project_type", "web_app")
        complexity = intent.get("complexity", "moderate")
        
        questions = []
        
        # Always ask about core features
        questions.extend(CLARIFYING_QUESTIONS[QuestionCategory.FUNCTIONALITY])
        
        # Add project type questions
        questions.extend(CLARIFYING_QUESTIONS[QuestionCategory.PROJECT_TYPE])
        
        # Add tech stack for web/api projects
        if project_type in ["web_app", "api", "mobile_web"]:
            questions.extend(CLARIFYING_QUESTIONS[QuestionCategory.TECH_STACK])
        
        # Add data model for complex projects
        if complexity in ["moderate", "complex", "enterprise"]:
            questions.extend(CLARIFYING_QUESTIONS[QuestionCategory.DATA_MODEL])
        
        # Add integration questions
        questions.extend(CLARIFYING_QUESTIONS[QuestionCategory.INTEGRATIONS])
        
        # Add preferences
        questions.extend(CLARIFYING_QUESTIONS[QuestionCategory.USER_PREFERENCE])
        
        # Sort by importance
        importance_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        questions.sort(key=lambda q: importance_order.get(q.get("importance", "medium"), 2))
        
        # Limit to reasonable number (can be skipped anyway)
        return questions[:8]
    
    def _generate_question_context(self, session: Dict, question: Dict) -> str:
        """Generate contextual message for a question"""
        base = "Thanks for that! "
        
        if question.get("options"):
            options_text = "\n".join([f"  • {opt}" for opt in question["options"]])
            return f"{base}{question['question']}\n\n{options_text}\n\n(Or describe in your own words, or say 'skip' to let me decide)"
        else:
            examples = question.get("examples", "")
            if examples:
                return f"{base}{question['question']}\n\n💡 {examples}\n\n(Or say 'skip' if not applicable)"
            return f"{base}{question['question']}"
    
    def _format_discovery_response(self, session: Dict) -> str:
        """Format the discovery phase response"""
        intent = session.get("intent_analysis", {})
        
        response = f"""🎯 **Got it!** I understand you want to build: 

**{intent.get('summary', session.get('original_request', 'your project'))}**

I've identified this as a **{intent.get('complexity', 'moderate')} complexity {intent.get('project_type', 'project').replace('_', ' ')}**.

To build this like a senior engineer would, I need to ask a few clarifying questions. This helps me:
- Choose the right architecture
- Select appropriate technologies  
- Design for scalability and maintainability
- Understand how this fits with your other systems

You can answer in detail, pick from options, or say **"skip"** to let me make professional decisions.

---

"""
        
        if session.get("questions_remaining"):
            q = session["questions_remaining"][0]
            response += self._generate_question_context(session, q)
        
        return response
    
    def _format_architecture_response(self, session: Dict) -> str:
        """Format the architecture design response"""
        design = session.get("system_design", {})
        
        response = f"""📐 **System Architecture Design**

**Project:** {design.get('project_name', 'New Project')}
**Architecture:** {design.get('architecture_type', 'Monolith').title()}

---

**🔧 Tech Stack:**
"""
        
        tech = design.get("tech_stack", {})
        if tech.get("frontend"):
            fe = tech["frontend"]
            response += f"- **Frontend:** {fe.get('framework', 'N/A')} + {fe.get('styling', 'CSS')}\n"
        if tech.get("backend"):
            be = tech["backend"]
            response += f"- **Backend:** {be.get('language', 'N/A')} ({be.get('framework', 'N/A')})\n"
        
        response += f"\n**📁 Files to Create ({len(design.get('file_structure', []))}):**\n"
        for f in design.get("file_structure", [])[:6]:
            response += f"- `{f.get('path', f.get('name', 'file'))}` - {f.get('purpose', '')}\n"
        
        if len(design.get("file_structure", [])) > 6:
            response += f"- ... and {len(design.get('file_structure', [])) - 6} more files\n"
        
        if design.get("api_endpoints"):
            response += f"\n**🌐 API Endpoints ({len(design.get('api_endpoints', []))}):**\n"
            for ep in design.get("api_endpoints", [])[:4]:
                response += f"- `{ep.get('method', 'GET')} {ep.get('path', '/')}` - {ep.get('purpose', '')}\n"
        
        if design.get("considerations"):
            response += f"\n**💡 Key Considerations:**\n"
            for c in design.get("considerations", [])[:3]:
                response += f"- {c}\n"
        
        response += "\n---\n\nReview this architecture. Say **'proceed'** to create the execution plan, or provide feedback to adjust."
        
        return response
    
    def _format_plan_response(self, session: Dict) -> str:
        """Format the execution plan response"""
        plan = session.get("execution_plan", [])
        
        response = f"""📋 **Execution Plan** ({len(plan)} steps)

I'll now create your project step by step:

"""
        for step in plan:
            status_icon = "⏳" if step["status"] == "pending" else "✅"
            response += f"{status_icon} **Step {step['step']}:** {step['description']}\n"
        
        response += f"""
---

**Ready to build!** 🚀

Say **'execute'**, **'go'**, or **'start'** to begin.
Say **'cancel'** to make changes.
"""
        return response
    
    def _build_architecture_context(self, session: Dict) -> Dict:
        """Build comprehensive context for architecture generation"""
        return {
            "original_request": session.get("original_request", ""),
            "intent": session.get("intent_analysis", {}),
            "user_answers": session.get("answers", {}),
            "questions_asked": [q.get("id") for q in session.get("questions_asked", [])],
            "existing_project_id": session.get("project_id"),
            "has_existing_code": bool(session.get("current_code"))
        }
    
    def _generate_fallback_architecture(self, session: Dict) -> Dict:
        """Generate a fallback architecture when AI fails"""
        intent = session.get("intent_analysis", {})
        project_type = intent.get("project_type", "web_app")
        
        base_designs = {
            "web_app": {
                "project_name": "web_project",
                "architecture_type": "monolith",
                "tech_stack": {
                    "frontend": {"framework": "Vanilla JS", "styling": "CSS"},
                    "backend": None
                },
                "file_structure": [
                    {"path": "index.html", "purpose": "Main HTML file"},
                    {"path": "styles.css", "purpose": "Styles"},
                    {"path": "app.js", "purpose": "Application logic"}
                ]
            },
            "api": {
                "project_name": "api_server",
                "architecture_type": "monolith",
                "tech_stack": {
                    "backend": {"language": "Python", "framework": "FastAPI"}
                },
                "file_structure": [
                    {"path": "main.py", "purpose": "API server"},
                    {"path": "requirements.txt", "purpose": "Dependencies"}
                ]
            },
            "game": {
                "project_name": "browser_game",
                "architecture_type": "static",
                "tech_stack": {
                    "frontend": {"framework": "Canvas API", "styling": "CSS"}
                },
                "file_structure": [
                    {"path": "index.html", "purpose": "Game container"},
                    {"path": "game.js", "purpose": "Game logic"},
                    {"path": "styles.css", "purpose": "Game styles"}
                ]
            }
        }
        
        return base_designs.get(project_type, base_designs["web_app"])
    
    def _determine_primary_language(self, session: Dict) -> str:
        """Determine the primary language for the project"""
        tech = session.get("tech_stack", {})
        
        if tech.get("backend", {}).get("language") == "Python":
            return "python"
        if tech.get("frontend", {}).get("framework") in ["React", "Vue", "Svelte"]:
            return "javascript"
        
        return "javascript"
    
    def _order_files_for_creation(self, files: List[Dict], implementation_order: List[str]) -> List[Dict]:
        """Order files based on implementation order or dependencies"""
        if implementation_order:
            ordered = []
            remaining = files.copy()
            
            for ordered_name in implementation_order:
                for f in remaining:
                    if ordered_name in f.get("path", f.get("name", "")):
                        ordered.append(f)
                        remaining.remove(f)
                        break
            
            ordered.extend(remaining)
            return ordered
        
        return files
    
    def _extract_json(self, text: str) -> Optional[Dict]:
        """Extract JSON from text that may contain other content"""
        # Try to find JSON block
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', text)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except:
                pass
        
        # Try to find raw JSON object
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        
        return None
    
    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """Get detailed session status"""
        session = self.get_session(session_id)
        if not session:
            return {"error": "Session not found"}
        
        return {
            "session_id": session_id,
            "phase": session["phase"],
            "intent": session.get("intent_analysis", {}).get("summary"),
            "questions_answered": len(session.get("questions_asked", [])),
            "questions_remaining": len(session.get("questions_remaining", [])),
            "has_architecture": bool(session.get("system_design")),
            "plan_steps": len(session.get("execution_plan", [])),
            "current_step": session.get("current_step", 0),
            "files_created": session.get("files_created", []),
            "created_at": session.get("created_at"),
            "updated_at": session.get("updated_at")
        }
    
    def reset_session(self, session_id: str) -> bool:
        """Reset/delete a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False


# Create singleton instance (initialized in server.py)
advanced_agent: AdvancedAutonomousAgent = None

def init_advanced_agent(ai_service_func: Callable, db):
    """Initialize the advanced agent"""
    global advanced_agent
    advanced_agent = AdvancedAutonomousAgent(ai_service_func, db)
    return advanced_agent

def get_advanced_agent() -> AdvancedAutonomousAgent:
    """Get the advanced agent instance"""
    return advanced_agent
