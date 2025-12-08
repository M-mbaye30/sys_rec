"""Services métier de l'application"""
from .embedding_service import EmbeddingService, get_embedding_service
from .student_service import StudentService
from .recommendation_service import RecommendationService

__all__ = [
    'EmbeddingService',
    'get_embedding_service',
    'StudentService',
    'RecommendationService'
]
