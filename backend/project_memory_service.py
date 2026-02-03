"""
Project History & Memory Service
Enables the autonomous agent to remember and reference past projects
for systems-level thinking across the user's app ecosystem.
"""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from bson import ObjectId

logger = logging.getLogger(__name__)


class ProjectMemoryService:
    """
    Service for storing and retrieving project history
    to give the autonomous agent context about past work.
    """
    
    def __init__(self, db):
        self.db = db
        self.memories_collection = db.project_memories
        self.summaries_collection = db.project_summaries
        
    async def record_project_creation(
        self,
        user_id: str,
        project_id: str,
        project_name: str,
        description: str,
        tech_stack: Dict[str, Any],
        file_structure: List[str],
        intent: str,
        agent_session_id: str = None
    ) -> Dict[str, Any]:
        """Record a new project creation in memory"""
        
        memory = {
            "user_id": user_id,
            "project_id": project_id,
            "project_name": project_name,
            "description": description,
            "tech_stack": tech_stack,
            "file_structure": file_structure,
            "original_intent": intent,
            "agent_session_id": agent_session_id,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "connections": [],  # Related projects
            "tags": self._extract_tags(description, tech_stack),
            "status": "active"
        }
        
        result = await self.memories_collection.insert_one(memory)
        memory["_id"] = str(result.inserted_id)
        del memory["_id"] if "_id" in memory else None
        
        return {
            "id": str(result.inserted_id),
            **{k: v for k, v in memory.items() if k != "_id"}
        }
    
    async def get_user_project_history(
        self,
        user_id: str,
        limit: int = 20,
        include_tech: str = None
    ) -> List[Dict[str, Any]]:
        """Get user's project history for agent context"""
        
        query = {"user_id": user_id, "status": "active"}
        
        if include_tech:
            query["$or"] = [
                {"tech_stack.frontend.framework": {"$regex": include_tech, "$options": "i"}},
                {"tech_stack.backend.framework": {"$regex": include_tech, "$options": "i"}},
                {"tags": {"$regex": include_tech, "$options": "i"}}
            ]
        
        cursor = self.memories_collection.find(
            query,
            {"_id": 0}
        ).sort("created_at", -1).limit(limit)
        
        projects = []
        async for doc in cursor:
            # Convert datetime to ISO string
            if "created_at" in doc and doc["created_at"]:
                doc["created_at"] = doc["created_at"].isoformat()
            if "updated_at" in doc and doc["updated_at"]:
                doc["updated_at"] = doc["updated_at"].isoformat()
            projects.append(doc)
        
        return projects
    
    async def get_related_projects(
        self,
        user_id: str,
        current_intent: str,
        tech_stack: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """Find projects that might relate to current work"""
        
        # Extract keywords from intent
        keywords = self._extract_keywords(current_intent)
        
        # Build query
        query = {
            "user_id": user_id,
            "status": "active",
            "$or": [
                {"tags": {"$in": keywords}},
                {"description": {"$regex": "|".join(keywords), "$options": "i"}},
                {"original_intent": {"$regex": "|".join(keywords), "$options": "i"}}
            ]
        }
        
        cursor = self.memories_collection.find(
            query,
            {"_id": 0}
        ).sort("created_at", -1).limit(5)
        
        related = []
        async for doc in cursor:
            if "created_at" in doc and doc["created_at"]:
                doc["created_at"] = doc["created_at"].isoformat()
            if "updated_at" in doc and doc["updated_at"]:
                doc["updated_at"] = doc["updated_at"].isoformat()
            related.append(doc)
        
        return related
    
    async def add_project_connection(
        self,
        user_id: str,
        project_id: str,
        connected_project_id: str,
        connection_type: str = "integrates_with"
    ) -> bool:
        """Add a connection between two projects"""
        
        result = await self.memories_collection.update_one(
            {"user_id": user_id, "project_id": project_id},
            {
                "$push": {
                    "connections": {
                        "project_id": connected_project_id,
                        "type": connection_type,
                        "added_at": datetime.now(timezone.utc).isoformat()
                    }
                },
                "$set": {"updated_at": datetime.now(timezone.utc)}
            }
        )
        
        return result.modified_count > 0
    
    async def update_project_summary(
        self,
        user_id: str,
        project_id: str,
        summary: str,
        features: List[str] = None,
        lessons_learned: List[str] = None
    ) -> bool:
        """Update project with AI-generated summary"""
        
        update = {
            "$set": {
                "ai_summary": summary,
                "updated_at": datetime.now(timezone.utc)
            }
        }
        
        if features:
            update["$set"]["features"] = features
        if lessons_learned:
            update["$set"]["lessons_learned"] = lessons_learned
        
        result = await self.memories_collection.update_one(
            {"user_id": user_id, "project_id": project_id},
            update
        )
        
        return result.modified_count > 0
    
    async def get_context_for_agent(
        self,
        user_id: str,
        current_intent: str
    ) -> Dict[str, Any]:
        """
        Generate rich context for the autonomous agent
        including past projects and potential connections.
        """
        
        # Get recent projects
        recent = await self.get_user_project_history(user_id, limit=10)
        
        # Get related projects
        related = await self.get_related_projects(user_id, current_intent)
        
        # Extract patterns from user's work
        patterns = self._analyze_user_patterns(recent)
        
        return {
            "total_projects": len(recent),
            "recent_projects": recent[:5],
            "related_to_current": related,
            "user_patterns": patterns,
            "suggested_connections": self._suggest_connections(related, current_intent)
        }
    
    def _extract_tags(self, description: str, tech_stack: Dict) -> List[str]:
        """Extract searchable tags from project info"""
        tags = []
        
        # From tech stack
        if tech_stack:
            if tech_stack.get("frontend", {}).get("framework"):
                tags.append(tech_stack["frontend"]["framework"].lower())
            if tech_stack.get("backend", {}).get("framework"):
                tags.append(tech_stack["backend"]["framework"].lower())
            if tech_stack.get("backend", {}).get("language"):
                tags.append(tech_stack["backend"]["language"].lower())
        
        # Common keywords from description
        keywords = ["api", "app", "web", "game", "tool", "dashboard", "chat", 
                   "auth", "payment", "database", "crud", "realtime", "ai"]
        
        desc_lower = description.lower()
        for kw in keywords:
            if kw in desc_lower:
                tags.append(kw)
        
        return list(set(tags))
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text"""
        import re
        
        # Remove common words
        stop_words = {"a", "an", "the", "is", "are", "was", "were", "be", "been",
                     "being", "have", "has", "had", "do", "does", "did", "will",
                     "would", "could", "should", "may", "might", "must", "shall",
                     "can", "need", "dare", "ought", "used", "to", "of", "in",
                     "for", "on", "with", "at", "by", "from", "as", "into",
                     "through", "during", "before", "after", "above", "below",
                     "between", "under", "again", "further", "then", "once",
                     "here", "there", "when", "where", "why", "how", "all",
                     "each", "few", "more", "most", "other", "some", "such",
                     "no", "nor", "not", "only", "own", "same", "so", "than",
                     "too", "very", "just", "build", "create", "make", "me", "i", "want"}
        
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        keywords = [w for w in words if w not in stop_words]
        
        return list(set(keywords))[:10]
    
    def _analyze_user_patterns(self, projects: List[Dict]) -> Dict[str, Any]:
        """Analyze patterns in user's past projects"""
        
        if not projects:
            return {"preferred_tech": [], "common_features": [], "project_types": []}
        
        tech_counts = {}
        feature_counts = {}
        
        for proj in projects:
            # Count tech stack usage
            tech = proj.get("tech_stack", {})
            if tech.get("frontend", {}).get("framework"):
                fw = tech["frontend"]["framework"]
                tech_counts[fw] = tech_counts.get(fw, 0) + 1
            if tech.get("backend", {}).get("language"):
                lang = tech["backend"]["language"]
                tech_counts[lang] = tech_counts.get(lang, 0) + 1
            
            # Count tags/features
            for tag in proj.get("tags", []):
                feature_counts[tag] = feature_counts.get(tag, 0) + 1
        
        return {
            "preferred_tech": sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "common_features": sorted(feature_counts.items(), key=lambda x: x[1], reverse=True)[:5],
            "total_analyzed": len(projects)
        }
    
    def _suggest_connections(self, related: List[Dict], intent: str) -> List[str]:
        """Suggest how current project might connect to past work"""
        
        suggestions = []
        intent_lower = intent.lower()
        
        for proj in related[:3]:
            name = proj.get("project_name", "")
            
            if "api" in intent_lower and "api" in proj.get("tags", []):
                suggestions.append(f"Could share API patterns with '{name}'")
            elif "auth" in intent_lower or "login" in intent_lower:
                suggestions.append(f"Could reuse auth system from '{name}'")
            elif any(t in intent_lower for t in ["data", "database", "store"]):
                suggestions.append(f"Could integrate with data layer from '{name}'")
            elif proj.get("tech_stack", {}).get("frontend"):
                suggestions.append(f"Similar frontend stack as '{name}' - consider component reuse")
        
        return suggestions[:3]


# Singleton instance
_memory_service: ProjectMemoryService = None

def init_project_memory(db):
    global _memory_service
    _memory_service = ProjectMemoryService(db)
    return _memory_service

def get_project_memory() -> ProjectMemoryService:
    return _memory_service
