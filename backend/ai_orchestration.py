"""
AI Team Phase 5: Multi-Agent Orchestration System
KSR Shiesty Vibes IDE

Features:
- Agent chaining for complex tasks
- Parallel specialist deployment
- Code review pipeline
- Intelligent task decomposition
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
import asyncio

logger = logging.getLogger(__name__)

# Task decomposition patterns
TASK_PATTERNS = {
    "full_feature": {
        "description": "Build a complete feature",
        "chain": ["king", "dooski", "drewfilmedit", "drewshibesty"],
        "steps": [
            {"agent": "king", "task": "Design architecture and component structure"},
            {"agent": "dooski", "task": "Implement core functionality"},
            {"agent": "drewfilmedit", "task": "Apply styling and animations"},
            {"agent": "drewshibesty", "task": "Security audit and optimization"}
        ]
    },
    "code_review": {
        "description": "Comprehensive code review",
        "chain": ["drewshibesty", "king", "drewski"],
        "steps": [
            {"agent": "drewshibesty", "task": "Security and performance analysis"},
            {"agent": "king", "task": "Architecture and best practices review"},
            {"agent": "drewski", "task": "Documentation and readability suggestions"}
        ]
    },
    "bug_hunt": {
        "description": "Find and fix bugs",
        "chain": ["dooski", "drewshibesty"],
        "steps": [
            {"agent": "dooski", "task": "Identify and fix the bug"},
            {"agent": "drewshibesty", "task": "Verify fix doesn't introduce vulnerabilities"}
        ]
    },
    "refactor": {
        "description": "Refactor and optimize code",
        "chain": ["king", "dooski", "drewshibesty"],
        "steps": [
            {"agent": "king", "task": "Plan refactoring strategy"},
            {"agent": "dooski", "task": "Execute refactoring"},
            {"agent": "drewshibesty", "task": "Performance validation"}
        ]
    },
    "ui_overhaul": {
        "description": "Complete UI redesign",
        "chain": ["king", "drewfilmedit", "dooski"],
        "steps": [
            {"agent": "king", "task": "Design component hierarchy"},
            {"agent": "drewfilmedit", "task": "Create visual design and animations"},
            {"agent": "dooski", "task": "Implement UI components"}
        ]
    }
}

# Code review rules by specialist
CODE_REVIEW_RULES = {
    "drewshibesty": {
        "name": "Security & Performance",
        "checks": [
            {"id": "xss", "name": "XSS Prevention", "pattern": ["innerHTML", "dangerouslySetInnerHTML", "eval("], "severity": "high"},
            {"id": "sql", "name": "SQL Injection", "pattern": ["execute(", "raw(", "f\"SELECT", "f'SELECT"], "severity": "critical"},
            {"id": "secrets", "name": "Hardcoded Secrets", "pattern": ["password=", "api_key=", "secret=", "token="], "severity": "critical"},
            {"id": "console", "name": "Console Logs", "pattern": ["console.log", "print("], "severity": "low"},
            {"id": "perf", "name": "Performance", "pattern": ["for.*in.*for", "setTimeout.*loop", ".map(.*).map("], "severity": "medium"}
        ]
    },
    "drewfilmedit": {
        "name": "Visual & UX",
        "checks": [
            {"id": "a11y", "name": "Accessibility", "pattern": ["<img", "<button", "<input"], "needs": ["alt=", "aria-", "role="], "severity": "medium"},
            {"id": "responsive", "name": "Responsive Design", "pattern": ["px", "width:", "height:"], "severity": "low"},
            {"id": "animation", "name": "Animation Performance", "pattern": ["transition:", "animation:", "@keyframes"], "severity": "low"}
        ]
    },
    "king": {
        "name": "Architecture",
        "checks": [
            {"id": "complexity", "name": "Cyclomatic Complexity", "pattern": ["if.*if.*if", "switch.*case.*case.*case"], "severity": "medium"},
            {"id": "coupling", "name": "Tight Coupling", "pattern": ["import.*import.*import"], "severity": "low"},
            {"id": "dry", "name": "DRY Violations", "pattern": [], "severity": "low"},
            {"id": "solid", "name": "SOLID Principles", "pattern": [], "severity": "medium"}
        ]
    }
}


class OrchestrationEngine:
    """Emperor's orchestration engine for multi-agent tasks"""
    
    def __init__(self):
        self.active_chains: Dict[str, Dict] = {}
        self.chain_results: Dict[str, List[Dict]] = {}
    
    def detect_task_pattern(self, message: str) -> Optional[str]:
        """Detect which task pattern matches the user request"""
        message_lower = message.lower()
        
        # Full feature keywords
        if any(kw in message_lower for kw in ["build", "create", "implement", "full", "complete", "entire"]):
            if any(kw in message_lower for kw in ["feature", "component", "module", "system"]):
                return "full_feature"
        
        # Code review keywords
        if any(kw in message_lower for kw in ["review", "check", "analyze", "audit"]):
            return "code_review"
        
        # Bug hunt keywords
        if any(kw in message_lower for kw in ["bug", "fix", "error", "broken", "not working"]):
            return "bug_hunt"
        
        # Refactor keywords
        if any(kw in message_lower for kw in ["refactor", "clean", "optimize", "improve"]):
            return "refactor"
        
        # UI keywords
        if any(kw in message_lower for kw in ["ui", "design", "style", "visual", "look"]):
            return "ui_overhaul"
        
        return None
    
    def create_chain(self, chain_id: str, pattern_name: str, user_request: str) -> Dict:
        """Create a new agent chain"""
        pattern = TASK_PATTERNS.get(pattern_name)
        if not pattern:
            return {"error": f"Unknown pattern: {pattern_name}"}
        
        chain = {
            "id": chain_id,
            "pattern": pattern_name,
            "description": pattern["description"],
            "user_request": user_request,
            "agents": pattern["chain"],
            "steps": pattern["steps"],
            "current_step": 0,
            "status": "created",
            "results": [],
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        
        self.active_chains[chain_id] = chain
        self.chain_results[chain_id] = []
        
        return chain
    
    def get_next_step(self, chain_id: str) -> Optional[Dict]:
        """Get the next step in the chain"""
        chain = self.active_chains.get(chain_id)
        if not chain:
            return None
        
        if chain["current_step"] >= len(chain["steps"]):
            chain["status"] = "completed"
            return None
        
        step = chain["steps"][chain["current_step"]]
        return {
            "step_number": chain["current_step"] + 1,
            "total_steps": len(chain["steps"]),
            "agent": step["agent"],
            "task": step["task"],
            "chain_context": {
                "pattern": chain["pattern"],
                "user_request": chain["user_request"],
                "previous_results": chain["results"]
            }
        }
    
    def complete_step(self, chain_id: str, result: Dict) -> Dict:
        """Mark a step as complete and advance the chain"""
        chain = self.active_chains.get(chain_id)
        if not chain:
            return {"error": "Chain not found"}
        
        chain["results"].append({
            "step": chain["current_step"],
            "agent": chain["steps"][chain["current_step"]]["agent"],
            "result": result,
            "completed_at": datetime.now(timezone.utc).isoformat()
        })
        
        chain["current_step"] += 1
        
        if chain["current_step"] >= len(chain["steps"]):
            chain["status"] = "completed"
        else:
            chain["status"] = "in_progress"
        
        return {
            "success": True,
            "chain_status": chain["status"],
            "completed_steps": chain["current_step"],
            "total_steps": len(chain["steps"])
        }
    
    def get_chain_summary(self, chain_id: str) -> Dict:
        """Get summary of a completed chain"""
        chain = self.active_chains.get(chain_id)
        if not chain:
            return {"error": "Chain not found"}
        
        return {
            "id": chain_id,
            "pattern": chain["pattern"],
            "status": chain["status"],
            "steps_completed": len(chain["results"]),
            "total_steps": len(chain["steps"]),
            "results": chain["results"],
            "agents_involved": chain["agents"]
        }


class CodeReviewEngine:
    """Automated code review using specialist rules"""
    
    def __init__(self):
        self.rules = CODE_REVIEW_RULES
    
    def review_code(self, code: str, language: str = "javascript") -> Dict:
        """Run all specialist reviews on code"""
        results = {
            "summary": {
                "total_issues": 0,
                "critical": 0,
                "high": 0,
                "medium": 0,
                "low": 0
            },
            "specialists": {},
            "recommendations": []
        }
        
        for specialist_id, specialist in self.rules.items():
            specialist_results = self._run_specialist_review(code, specialist)
            results["specialists"][specialist_id] = {
                "name": specialist["name"],
                "issues": specialist_results["issues"],
                "passed": specialist_results["passed"]
            }
            
            # Aggregate counts
            for issue in specialist_results["issues"]:
                results["summary"]["total_issues"] += 1
                results["summary"][issue["severity"]] += 1
        
        # Generate recommendations
        results["recommendations"] = self._generate_recommendations(results)
        
        return results
    
    def _run_specialist_review(self, code: str, specialist: Dict) -> Dict:
        """Run a single specialist's review"""
        issues = []
        passed = []
        
        for check in specialist["checks"]:
            found_patterns = []
            for pattern in check.get("pattern", []):
                if pattern.lower() in code.lower():
                    found_patterns.append(pattern)
            
            if found_patterns:
                # Check if it needs something (like alt= for images)
                needs = check.get("needs", [])
                if needs:
                    missing_needs = [n for n in needs if n.lower() not in code.lower()]
                    if missing_needs:
                        issues.append({
                            "check_id": check["id"],
                            "name": check["name"],
                            "severity": check["severity"],
                            "found": found_patterns,
                            "missing": missing_needs,
                            "message": f"Found {check['name']} patterns but missing: {', '.join(missing_needs)}"
                        })
                    else:
                        passed.append(check["id"])
                else:
                    issues.append({
                        "check_id": check["id"],
                        "name": check["name"],
                        "severity": check["severity"],
                        "found": found_patterns,
                        "message": f"Potential {check['name']} issue detected"
                    })
            else:
                passed.append(check["id"])
        
        return {"issues": issues, "passed": passed}
    
    def _generate_recommendations(self, results: Dict) -> List[Dict]:
        """Generate actionable recommendations from review results"""
        recommendations = []
        
        # Critical issues first
        if results["summary"]["critical"] > 0:
            recommendations.append({
                "priority": "critical",
                "message": "🚨 Critical security issues detected! Address immediately before deployment.",
                "agent": "drewshibesty"
            })
        
        # High severity
        if results["summary"]["high"] > 0:
            recommendations.append({
                "priority": "high",
                "message": "⚠️ High severity issues found. Review security patterns.",
                "agent": "drewshibesty"
            })
        
        # Architecture issues
        arch_issues = results["specialists"].get("king", {}).get("issues", [])
        if arch_issues:
            recommendations.append({
                "priority": "medium",
                "message": "🏗️ Consider refactoring for better architecture.",
                "agent": "king"
            })
        
        # Visual issues
        visual_issues = results["specialists"].get("drewfilmedit", {}).get("issues", [])
        if visual_issues:
            recommendations.append({
                "priority": "low",
                "message": "🎨 UI/UX improvements available.",
                "agent": "drewfilmedit"
            })
        
        if not recommendations:
            recommendations.append({
                "priority": "info",
                "message": "✅ Code looks good! No major issues detected.",
                "agent": "emperor"
            })
        
        return recommendations


# Global instances
orchestration_engine = OrchestrationEngine()
code_review_engine = CodeReviewEngine()


# Export functions
def detect_orchestration_need(message: str) -> Optional[Dict]:
    """Check if message requires multi-agent orchestration"""
    pattern = orchestration_engine.detect_task_pattern(message)
    if pattern:
        return {
            "needs_orchestration": True,
            "pattern": pattern,
            "description": TASK_PATTERNS[pattern]["description"],
            "agents": TASK_PATTERNS[pattern]["chain"]
        }
    return {"needs_orchestration": False}


def start_orchestration(user_id: str, message: str, pattern: str) -> Dict:
    """Start a new orchestration chain"""
    chain_id = f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    return orchestration_engine.create_chain(chain_id, pattern, message)


def get_orchestration_step(chain_id: str) -> Optional[Dict]:
    """Get the next step in an orchestration chain"""
    return orchestration_engine.get_next_step(chain_id)


def complete_orchestration_step(chain_id: str, result: Dict) -> Dict:
    """Complete a step in the orchestration chain"""
    return orchestration_engine.complete_step(chain_id, result)


def get_orchestration_summary(chain_id: str) -> Dict:
    """Get summary of an orchestration chain"""
    return orchestration_engine.get_chain_summary(chain_id)


def review_code(code: str, language: str = "javascript") -> Dict:
    """Run automated code review"""
    return code_review_engine.review_code(code, language)


def get_available_patterns() -> Dict:
    """Get all available orchestration patterns"""
    return {
        name: {
            "description": pattern["description"],
            "agents": pattern["chain"],
            "steps": len(pattern["steps"])
        }
        for name, pattern in TASK_PATTERNS.items()
    }
