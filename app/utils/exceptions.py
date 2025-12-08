"""
Exceptions personnalisées pour l'application.
"""


class RecSysException(Exception):
    """Exception de base pour l'application"""
    def __init__(self, message: str, code: int = 500):
        self.message = message
        self.code = code
        super().__init__(self.message)


class DatabaseError(RecSysException):
    """Erreur liée à la base de données"""
    def __init__(self, message: str):
        super().__init__(message, code=500)


class CacheError(RecSysException):
    """Erreur liée au cache Redis"""
    def __init__(self, message: str):
        super().__init__(message, code=500)


class ModelNotFoundError(RecSysException):
    """Erreur: modèle ML non trouvé"""
    def __init__(self, model_name: str):
        message = f"Modèle non trouvé: {model_name}"
        super().__init__(message, code=500)


class StudentNotFoundError(RecSysException):
    """Erreur: étudiant non trouvé"""
    def __init__(self, student_id: int):
        message = f"Étudiant avec ID {student_id} non trouvé"
        super().__init__(message, code=404)


class UniversityNotFoundError(RecSysException):
    """Erreur: université non trouvée"""
    def __init__(self, university_id: int):
        message = f"Université avec ID {university_id} non trouvée"
        super().__init__(message, code=404)


class ValidationError(RecSysException):
    """Erreur de validation des données"""
    def __init__(self, message: str, field: str = None):
        self.field = field
        if field:
            message = f"Erreur de validation sur le champ '{field}': {message}"
        super().__init__(message, code=400)


class FileUploadError(RecSysException):
    """Erreur lors de l'upload de fichier"""
    def __init__(self, message: str):
        super().__init__(message, code=400)


class PDFExtractionError(RecSysException):
    """Erreur lors de l'extraction de texte depuis un PDF"""
    def __init__(self, message: str):
        super().__init__(message, code=400)


class RecommendationError(RecSysException):
    """Erreur lors de la génération de recommandations"""
    def __init__(self, message: str):
        super().__init__(message, code=500)


class InvalidFilterError(RecSysException):
    """Erreur: filtres de recherche invalides"""
    def __init__(self, message: str):
        super().__init__(message, code=400)
