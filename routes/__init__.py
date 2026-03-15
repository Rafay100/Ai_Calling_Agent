"""
Routes Package

Contains all API route handlers for the AI Calling Agent.
"""

# Import routers - will work with whatever database is configured
from routes.voice_routes import router as voice_router
from routes.analytics_routes import router as analytics_router
from routes.call_routes import router as call_router

__all__ = [
    "voice_router",
    "analytics_router",
    "call_router",
]
