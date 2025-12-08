"""
Schémas Pydantic pour les recommandations.
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from .student_schemas import StudentProfile
from .university_schemas import UniversityResponse


class RecommendationRequest(BaseModel):
    """Requête de recommandation"""
    # Profil étudiant
    profile: StudentProfile
    
    # Options de recommandation
    limit: int = Field(5, ge=1, le=20, description="Nombre de recommandations")
    include_details: bool = Field(True, description="Inclure les détails de scoring")


class BonusDetails(BaseModel):
    """Détails des bonus appliqués"""
    score_base: float = Field(..., description="Score hybride de base")
    bonus_filiere: float = Field(0.0, description="Bonus pour correspondance de filière")
    bonus_region: float = Field(0.0, description="Bonus pour région préférée")
    bonus_public: float = Field(0.0, description="Bonus pour établissement public")


class UniversityRecommendation(BaseModel):
    """Une recommandation d'université"""
    # Informations de base
    id: int
    nom: str
    faculte: str
    filiere: str
    localisation: str
    cout: int
    capacite_logement: int
    criteres_admission: str
    type: str
    classement: Optional[int] = None
    
    # Scoring
    score: float = Field(..., description="Score final de recommandation")
    explanation: Optional[str] = Field(None, description="Explication de la recommandation")
    bonus_details: Optional[BonusDetails] = None


class ContextExtracted(BaseModel):
    """Contexte extrait du profil"""
    region: Optional[str] = None
    budget: Optional[int] = None
    filiere: Optional[str] = None
    logement: bool = False
    mode_apprentissage: Optional[str] = None
    bac: Optional[str] = None
    moyenne: Optional[float] = None


class RecommendationResponse(BaseModel):
    """Réponse de recommandation"""
    # Profil analysé
    profile_analyzed: str = Field(..., description="Version textuelle du profil analysé")
    context_extracted: ContextExtracted
    
    # Recommandations
    recommendations: List[UniversityRecommendation]
    count: int = Field(..., description="Nombre de recommandations retournées")


class FileRecommendationRequest(BaseModel):
    """Requête de recommandation depuis un fichier (metadata)"""
    limit: int = Field(5, ge=1, le=20)
    include_details: bool = Field(True)
