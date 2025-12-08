"""Schémas Pydantic pour la validation des données"""
from .student_schemas import (
    StudentBase,
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    StudentProfile
)
from .university_schemas import (
    UniversityBase,
    UniversityResponse,
    UniversityFilter,
    UniversitySearchResult
)
from .recommendation_schemas import (
    RecommendationRequest,
    RecommendationResponse,
    UniversityRecommendation,
    BonusDetails,
    ContextExtracted,
    FileRecommendationRequest
)

__all__ = [
    'StudentBase',
    'StudentCreate',
    'StudentUpdate',
    'StudentResponse',
    'StudentProfile',
    'UniversityBase',
    'UniversityResponse',
    'UniversityFilter',
    'UniversitySearchResult',
    'RecommendationRequest',
    'RecommendationResponse',
    'UniversityRecommendation',
    'BonusDetails',
    'ContextExtracted',
    'FileRecommendationRequest'
]
