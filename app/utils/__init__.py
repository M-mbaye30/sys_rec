"""Utilitaires de l'application"""
from .logger import setup_logger, app_logger, log_request, log_performance
from .exceptions import (
    RecSysException,
    DatabaseError,
    CacheError,
    ModelNotFoundError,
    StudentNotFoundError,
    UniversityNotFoundError,
    ValidationError,
    FileUploadError,
    PDFExtractionError,
    RecommendationError,
    InvalidFilterError
)

__all__ = [
    'setup_logger',
    'app_logger',
    'log_request',
    'log_performance',
    'RecSysException',
    'DatabaseError',
    'CacheError',
    'ModelNotFoundError',
    'StudentNotFoundError',
    'UniversityNotFoundError',
    'ValidationError',
    'FileUploadError',
    'PDFExtractionError',
    'RecommendationError',
    'InvalidFilterError'
]
