"""
Autonomous Agent System - KSR Shiesty Vibes IDE
Phase 6: True Autonomous Coding Agent

Features:
- Intent understanding with clarifying questions
- Automatic project/file creation
- Real code generation via GPT
- Multi-step task execution
- Memory and context retention
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
import asyncio
import json
import re
import os

logger = logging.getLogger(__name__)

# Intent Classification Patterns
INTENT_PATTERNS = {
    "create_project": {
        "keywords": ["build", "create", "make", "start", "new project", "develop", "construct"],
        "questions": [
            "What type of application would you like to build? (web app, API, game, tool, etc.)",
            "What's the main purpose or functionality?",
            "Any specific technologies or frameworks you prefer?"
        ]
    },
    "add_feature": {
        "keywords": ["add", "implement", "include", "feature", "functionality", "integrate"],
        "questions": [
            "Can you describe the feature in more detail?",
            "How should this feature interact with existing code?"
        ]
    },
    "fix_bug": {
        "keywords": ["fix", "bug", "error", "broken", "not working", "issue", "problem"],
        "questions": [
            "What's the expected behavior vs actual behavior?",
            "Any error messages you're seeing?"
        ]
    },
    "refactor": {
        "keywords": ["refactor", "improve", "optimize", "clean up", "restructure"],
        "questions": [
            "What aspects should be improved? (performance, readability, structure)",
            "Any specific patterns or practices you want applied?"
        ]
    },
    "explain": {
        "keywords": ["explain", "how does", "what is", "why", "understand", "help me"],
        "questions": []
    },
    "creative": {
        "keywords": ["something cool", "surprise me", "creative", "interesting", "fun"],
        "questions": [
            "What type of project excites you? (game, visualization, tool, app)",
            "Any themes or topics you're interested in?",
            "Should it be practical or more experimental?"
        ]
    }
}

# Project Templates
PROJECT_TEMPLATES = {
    "web_app": {
        "name": "Web Application",
        "language": "javascript",
        "files": [
            {"name": "index.html", "template": "html_template"},
            {"name": "styles.css", "template": "css_template"},
            {"name": "app.js", "template": "js_app_template"}
        ]
    },
    "react_app": {
        "name": "React Application",
        "language": "javascript",
        "files": [
            {"name": "App.jsx", "template": "react_app_template"},
            {"name": "index.js", "template": "react_index_template"},
            {"name": "styles.css", "template": "css_template"}
        ]
    },
    "python_script": {
        "name": "Python Script",
        "language": "python",
        "files": [
            {"name": "main.py", "template": "python_template"},
            {"name": "requirements.txt", "template": "requirements_template"}
        ]
    },
    "api_server": {
        "name": "API Server",
        "language": "python",
        "files": [
            {"name": "server.py", "template": "fastapi_template"},
            {"name": "requirements.txt", "template": "api_requirements_template"}
        ]
    },
    "game": {
        "name": "Browser Game",
        "language": "javascript",
        "files": [
            {"name": "index.html", "template": "game_html_template"},
            {"name": "game.js", "template": "game_js_template"},
            {"name": "styles.css", "template": "game_css_template"}
        ]
    },
    "cli_tool": {
        "name": "CLI Tool",
        "language": "python",
        "files": [
            {"name": "cli.py", "template": "cli_template"},
            {"name": "requirements.txt", "template": "cli_requirements_template"}
        ]
    }
}

# Agent Action Types
class AgentAction:
    ASK_QUESTION = "ask_question"
    CREATE_PROJECT = "create_project"
    CREATE_FILE = "create_file"
    UPDATE_FILE = "update_file"
    DELETE_FILE = "delete_file"
    RUN_CODE = "run_code"
    GENERATE_CODE = "generate_code"
    EXPLAIN = "explain"
    COMPLETE = "complete"


class AutonomousAgent:
    """
    Autonomous coding agent that can understand intent,
    ask questions, and execute multi-step tasks
    """
    
    def __init__(self, ai_service, db):
        self.ai_service = ai_service
        self.db = db
        self.sessions: Dict[str, Dict] = {}
        
    def get_or_create_session(self, user_id: str, session_id: str = None) -> Dict:
        """Get existing session or create new one"""
        if session_id and session_id in self.sessions:
            return self.sessions[session_id]
        
        new_session = {
            "id": session_id or f"agent_{datetime.now(timezone.utc).timestamp()}",
            "user_id": user_id,
            "state": "idle",
            "intent": None,
            "context": {},
            "pending_questions": [],
            "answers": {},
            "plan": [],
            "current_step": 0,
            "history": [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "project_id": None,
            "files_created": []
        }
        
        self.sessions[new_session["id"]] = new_session
        return new_session
    
    def classify_intent(self, message: str) -> Dict[str, Any]:
        """Classify user intent from message"""
        message_lower = message.lower()
        
        best_match = None
        best_score = 0
        
        for intent_type, config in INTENT_PATTERNS.items():
            score = sum(1 for kw in config["keywords"] if kw in message_lower)
            if score > best_score:
                best_score = score
                best_match = intent_type
        
        # Default to creative if no clear match
        if best_match is None or best_score == 0:
            best_match = "creative"
        
        return {
            "type": best_match,
            "confidence": min(best_score / 3, 1.0),
            "questions": INTENT_PATTERNS[best_match]["questions"]
        }
    
    def select_template(self, answers: Dict, message: str) -> str:
        """Select best project template based on answers and message"""
        message_lower = message.lower()
        
        # Check for specific keywords
        if any(kw in message_lower for kw in ["game", "play", "interactive"]):
            return "game"
        if any(kw in message_lower for kw in ["api", "server", "backend", "rest"]):
            return "api_server"
        if any(kw in message_lower for kw in ["react", "component", "ui"]):
            return "react_app"
        if any(kw in message_lower for kw in ["cli", "command", "terminal", "script"]):
            return "cli_tool"
        if any(kw in message_lower for kw in ["python", "data", "analysis"]):
            return "python_script"
        
        # Check answers
        type_answer = answers.get("project_type", "").lower()
        if "game" in type_answer:
            return "game"
        if "api" in type_answer or "server" in type_answer:
            return "api_server"
        if "react" in type_answer:
            return "react_app"
        
        # Default to web app
        return "web_app"
    
    def create_execution_plan(self, session: Dict, message: str) -> List[Dict]:
        """Create a multi-step execution plan"""
        intent = session["intent"]
        answers = session.get("answers", {})
        
        plan = []
        
        if intent["type"] == "create_project" or intent["type"] == "creative":
            template_id = self.select_template(answers, message)
            template = PROJECT_TEMPLATES[template_id]
            
            # Step 1: Create project
            plan.append({
                "action": AgentAction.CREATE_PROJECT,
                "description": f"Creating new {template['name']} project",
                "data": {
                    "template_id": template_id,
                    "name": self._generate_project_name(message, answers),
                    "language": template["language"]
                },
                "status": "pending"
            })
            
            # Step 2-N: Create files with generated code
            for file_config in template["files"]:
                plan.append({
                    "action": AgentAction.GENERATE_CODE,
                    "description": f"Generating code for {file_config['name']}",
                    "data": {
                        "filename": file_config["name"],
                        "template": file_config["template"],
                        "user_requirements": message
                    },
                    "status": "pending"
                })
                
                plan.append({
                    "action": AgentAction.CREATE_FILE,
                    "description": f"Creating {file_config['name']}",
                    "data": {
                        "filename": file_config["name"]
                    },
                    "status": "pending"
                })
            
            # Final step: Complete
            plan.append({
                "action": AgentAction.COMPLETE,
                "description": "Project ready! You can now run and edit your code.",
                "data": {},
                "status": "pending"
            })
            
        elif intent["type"] == "add_feature":
            plan.append({
                "action": AgentAction.GENERATE_CODE,
                "description": "Analyzing existing code and generating feature",
                "data": {"requirements": message},
                "status": "pending"
            })
            plan.append({
                "action": AgentAction.UPDATE_FILE,
                "description": "Updating code with new feature",
                "data": {},
                "status": "pending"
            })
            plan.append({
                "action": AgentAction.COMPLETE,
                "description": "Feature added! Review the changes.",
                "data": {},
                "status": "pending"
            })
            
        elif intent["type"] == "fix_bug":
            plan.append({
                "action": AgentAction.GENERATE_CODE,
                "description": "Analyzing code and finding bug",
                "data": {"requirements": message},
                "status": "pending"
            })
            plan.append({
                "action": AgentAction.UPDATE_FILE,
                "description": "Applying bug fix",
                "data": {},
                "status": "pending"
            })
            plan.append({
                "action": AgentAction.COMPLETE,
                "description": "Bug fixed! Test to verify.",
                "data": {},
                "status": "pending"
            })
            
        elif intent["type"] == "explain":
            plan.append({
                "action": AgentAction.EXPLAIN,
                "description": "Generating explanation",
                "data": {"question": message},
                "status": "pending"
            })
            plan.append({
                "action": AgentAction.COMPLETE,
                "description": "Explanation complete",
                "data": {},
                "status": "pending"
            })
        
        return plan
    
    def _generate_project_name(self, message: str, answers: Dict) -> str:
        """Generate a project name from context"""
        # Extract meaningful words
        words = re.findall(r'\b[a-zA-Z]{3,}\b', message.lower())
        
        # Filter out common words
        stop_words = {"build", "make", "create", "something", "cool", "want", "need", "please", "the", "and", "for"}
        meaningful = [w for w in words if w not in stop_words][:2]
        
        if meaningful:
            return "_".join(meaningful) + "_project"
        
        return f"new_project_{datetime.now().strftime('%H%M')}"
    
    async def process_message(self, user_id: str, message: str, session_id: str = None, 
                             current_code: str = None, project_id: str = None) -> Dict[str, Any]:
        """
        Main entry point - process a user message and return next action
        """
        session = self.get_or_create_session(user_id, session_id)
        session["project_id"] = project_id
        
        # Add to history
        session["history"].append({
            "role": "user",
            "content": message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # State machine
        if session["state"] == "idle":
            # Classify intent
            intent = self.classify_intent(message)
            session["intent"] = intent
            session["context"]["original_message"] = message
            session["context"]["current_code"] = current_code
            
            # If we have questions to ask
            if intent["questions"] and intent["confidence"] < 0.8:
                session["state"] = "gathering_info"
                session["pending_questions"] = intent["questions"].copy()
                
                return {
                    "action": AgentAction.ASK_QUESTION,
                    "session_id": session["id"],
                    "state": session["state"],
                    "intent": intent["type"],
                    "question": session["pending_questions"][0],
                    "remaining_questions": len(session["pending_questions"]) - 1,
                    "message": f"I'd like to help you {intent['type'].replace('_', ' ')}! Let me ask a few questions first."
                }
            else:
                # High confidence or no questions - proceed to planning
                session["state"] = "planning"
                session["plan"] = self.create_execution_plan(session, message)
                
                return {
                    "action": "plan_ready",
                    "session_id": session["id"],
                    "state": session["state"],
                    "intent": intent["type"],
                    "plan": session["plan"],
                    "message": f"Got it! Here's my plan to {intent['type'].replace('_', ' ')}:",
                    "ready_to_execute": True
                }
        
        elif session["state"] == "gathering_info":
            # Store answer
            question_index = len(session["answers"])
            session["answers"][f"q{question_index}"] = message
            
            # Remove answered question
            if session["pending_questions"]:
                session["pending_questions"].pop(0)
            
            # More questions?
            if session["pending_questions"]:
                return {
                    "action": AgentAction.ASK_QUESTION,
                    "session_id": session["id"],
                    "state": session["state"],
                    "question": session["pending_questions"][0],
                    "remaining_questions": len(session["pending_questions"]) - 1,
                    "message": "Thanks! One more thing..."
                }
            else:
                # All questions answered - create plan
                session["state"] = "planning"
                original_message = session["context"].get("original_message", message)
                session["plan"] = self.create_execution_plan(session, original_message)
                
                return {
                    "action": "plan_ready",
                    "session_id": session["id"],
                    "state": session["state"],
                    "plan": session["plan"],
                    "message": "Perfect! Here's what I'll do:",
                    "ready_to_execute": True
                }
        
        elif session["state"] == "planning" or session["state"] == "executing":
            # User said something during execution - could be confirmation or abort
            if any(word in message.lower() for word in ["yes", "go", "start", "execute", "do it", "proceed"]):
                session["state"] = "executing"
                return await self.execute_next_step(session)
            elif any(word in message.lower() for word in ["no", "stop", "cancel", "abort"]):
                session["state"] = "idle"
                session["plan"] = []
                return {
                    "action": "cancelled",
                    "session_id": session["id"],
                    "state": session["state"],
                    "message": "No problem! Let me know when you want to start something new."
                }
            else:
                # Treat as new input - update context
                session["context"]["additional_input"] = message
                return await self.execute_next_step(session)
        
        return {
            "action": "error",
            "message": "I'm not sure how to proceed. Please try again."
        }
    
    async def execute_next_step(self, session: Dict) -> Dict[str, Any]:
        """Execute the next step in the plan"""
        if session["current_step"] >= len(session["plan"]):
            session["state"] = "idle"
            return {
                "action": AgentAction.COMPLETE,
                "session_id": session["id"],
                "state": session["state"],
                "message": "All done! Your project is ready.",
                "files_created": session["files_created"]
            }
        
        step = session["plan"][session["current_step"]]
        step["status"] = "running"
        
        result = {
            "action": step["action"],
            "session_id": session["id"],
            "state": "executing",
            "step": session["current_step"] + 1,
            "total_steps": len(session["plan"]),
            "description": step["description"],
            "data": step["data"]
        }
        
        # Execute based on action type
        if step["action"] == AgentAction.CREATE_PROJECT:
            result["project_data"] = step["data"]
            result["message"] = f"Creating project: {step['data'].get('name', 'New Project')}"
            
        elif step["action"] == AgentAction.GENERATE_CODE:
            # This will be handled by the frontend/backend to call GPT
            result["needs_ai_generation"] = True
            result["generation_context"] = {
                "filename": step["data"].get("filename"),
                "template": step["data"].get("template"),
                "requirements": session["context"].get("original_message"),
                "additional_context": session["context"].get("additional_input"),
                "answers": session.get("answers", {})
            }
            result["message"] = f"Generating code for {step['data'].get('filename', 'file')}..."
            
        elif step["action"] == AgentAction.CREATE_FILE:
            result["file_data"] = step["data"]
            session["files_created"].append(step["data"].get("filename"))
            result["message"] = f"Creating file: {step['data'].get('filename')}"
            
        elif step["action"] == AgentAction.UPDATE_FILE:
            result["message"] = "Updating file with changes..."
            
        elif step["action"] == AgentAction.EXPLAIN:
            result["needs_ai_generation"] = True
            result["generation_context"] = {
                "type": "explanation",
                "question": step["data"].get("question")
            }
            
        elif step["action"] == AgentAction.COMPLETE:
            result["message"] = step["description"]
            result["files_created"] = session["files_created"]
        
        step["status"] = "complete"
        session["current_step"] += 1
        
        return result
    
    async def generate_code_for_step(self, session_id: str, step_data: Dict, 
                                     ai_response: str = None) -> Dict[str, Any]:
        """
        Called after AI generates code - stores result and continues
        """
        if session_id not in self.sessions:
            return {"error": "Session not found"}
        
        session = self.sessions[session_id]
        
        # Store generated code
        current_step = session["current_step"] - 1
        if current_step >= 0 and current_step < len(session["plan"]):
            session["plan"][current_step]["generated_code"] = ai_response
        
        # Continue to next step
        return await self.execute_next_step(session)
    
    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """Get current status of a session"""
        if session_id not in self.sessions:
            return {"error": "Session not found"}
        
        session = self.sessions[session_id]
        return {
            "session_id": session_id,
            "state": session["state"],
            "intent": session.get("intent", {}).get("type"),
            "current_step": session["current_step"],
            "total_steps": len(session["plan"]),
            "plan": session["plan"],
            "files_created": session["files_created"],
            "history_length": len(session["history"])
        }
    
    def reset_session(self, session_id: str) -> bool:
        """Reset a session to start fresh"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False


# Code generation prompts for different templates
CODE_GENERATION_PROMPTS = {
    "html_template": """Create an HTML file for: {requirements}

Requirements:
- Modern, semantic HTML5
- Include necessary meta tags
- Link to styles.css and app.js
- Create a clean, accessible structure
- Add meaningful content placeholders

Additional context: {additional_context}
User preferences: {answers}""",

    "css_template": """Create a CSS file for: {requirements}

Requirements:
- Modern CSS with variables
- Responsive design with media queries
- Clean, maintainable structure
- Smooth animations/transitions where appropriate
- Dark mode friendly colors

Additional context: {additional_context}""",

    "js_app_template": """Create a JavaScript file for: {requirements}

Requirements:
- Clean, modern ES6+ syntax
- Well-organized with clear functions
- Event listeners for interactivity
- Error handling
- Comments explaining key logic

Additional context: {additional_context}""",

    "react_app_template": """Create a React component for: {requirements}

Requirements:
- Functional component with hooks
- Clean state management
- Proper prop types
- Styled with inline or CSS modules
- Include loading/error states

Additional context: {additional_context}""",

    "python_template": """Create a Python script for: {requirements}

Requirements:
- Clean, PEP8 compliant code
- Proper error handling
- Clear function/class structure
- Docstrings for documentation
- Main block for execution

Additional context: {additional_context}""",

    "fastapi_template": """Create a FastAPI server for: {requirements}

Requirements:
- RESTful API structure
- Pydantic models for validation
- CORS middleware
- Error handling
- Basic CRUD operations

Additional context: {additional_context}""",

    "game_js_template": """Create a JavaScript game for: {requirements}

Requirements:
- Canvas-based or DOM-based game
- Game loop with requestAnimationFrame
- Keyboard/mouse controls
- Score tracking
- Game over/restart logic

Additional context: {additional_context}""",

    "cli_template": """Create a Python CLI tool for: {requirements}

Requirements:
- argparse for arguments
- Clear help messages
- Progress indicators
- Error handling
- Colorful output (optional)

Additional context: {additional_context}"""
}


def get_code_generation_prompt(template_id: str, context: Dict) -> str:
    """Get the prompt for code generation"""
    template = CODE_GENERATION_PROMPTS.get(template_id, CODE_GENERATION_PROMPTS["js_app_template"])
    
    return template.format(
        requirements=context.get("requirements", "general application"),
        additional_context=context.get("additional_context", "none"),
        answers=json.dumps(context.get("answers", {}), indent=2)
    )
