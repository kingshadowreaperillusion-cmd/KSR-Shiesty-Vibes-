"""
Routes Package
All API route modules for KSR Shiesty Vibes IDE
"""

from .auth_routes import router as auth_router
from .project_routes import router as project_router
from .ai_routes import router as ai_router
from .security_routes import router as security_router
from .chat_routes import router as chat_router
from .collab_routes import router as collab_router
from .omniui_routes import router as omniui_router
from .github_routes import router as github_router

__all__ = [
    'auth_router',
    'project_router', 
    'ai_router',
    'security_router',
    'chat_router',
    'collab_routes',
    'omniui_router',
    'github_router'
]
