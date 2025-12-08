"""
Schémas Pydantic pour les universités.
"""
from pydantic import BaseModel, Field
from typing import Optional


class UniversityBase(BaseModel):
    """Schéma de base pour une université"""
    nom: str = Field(..., min_length=1, max_length=200)
    faculte: str = Field(..., max_length=200)
    filiere: str = Field(..., max_length=200)
    localisation: str = Field(..., max_length=100)
    cout_annuel: int = Field(..., ge=0, description="Coût annuel en FCFA")
    capacite_logement: int = Field(..., ge=0)
    criteres_admission: str
    type_etablissement: str = Field(..., description="Public ou Privé")
    classement: Optional[int] = Field(None, ge=1)


class UniversityResponse(UniversityBase):
    """Schéma pour la réponse avec une université"""
    id: int
    
    class Config:
        from_attributes = True


class UniversityFilter(BaseModel):
    """Schéma pour filtrer les universités"""
    localisation: Optional[str] = None
    filiere: Optional[str] = None
    type_etablissement: Optional[str] = None
    cout_max: Optional[int] = Field(None, ge=0)
    cout_min: Optional[int] = Field(None, ge=0)
    capacite_logement_min: Optional[int] = Field(None, ge=0)
    classement_max: Optional[int] = Field(None, ge=1)
    
    # Pagination
    offset: int = Field(0, ge=0)
    limit: int = Field(20, ge=1, le=100)


class UniversitySearchResult(UniversityResponse):
    """Résultat de recherche d'université avec score"""
    score: Optional[float] = Field(None, description="Score de pertinence (0-1)")
    distance: Optional[float] = Field(None, description="Distance vectorielle")
