"""
Routes module initialization
"""

from .ai_routes import router as ai_router
from .github_routes import router as github_router

__all__ = ['ai_router', 'github_router']
