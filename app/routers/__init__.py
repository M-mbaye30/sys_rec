"""Routers FastAPI"""
from .recommendations import router as recommendations_router
from .students import router as students_router
from .universities import router as universities_router
from .health import router as health_router

__all__ = [
    'recommendations_router',
    'students_router',
    'universities_router',
    'health_router'
]
