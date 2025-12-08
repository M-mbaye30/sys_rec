"""
Schémas Pydantic pour les étudiants.
Gère la validation des données entrantes et sortantes.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict


class StudentBase(BaseModel):
    """Schéma de base pour un étudiant"""
    nom: str = Field(..., min_length=1, max_length=200, description="Nom de l'étudiant")
    type_bac: str = Field(..., description="Type de baccalauréat (S, L, etc.)")
    moyenne_bac: float = Field(..., ge=0, le=20, description="Moyenne du bac (0-20)")
    budget: int = Field(..., ge=0, description="Budget annuel en FCFA")
    filiere_souhaitee_1: str = Field(..., description="Première filière souhaitée")
    filiere_souhaitee_2: Optional[str] = Field(None, description="Deuxième filière souhaitée")
    
    @field_validator('type_bac')
    @classmethod
    def validate_bac_type(cls, v: str) -> str:
        """Valide le type de bac"""
        valid_types = ['S', 'L', 'T', 'STEG', 'G']
        v_upper = v.upper()
        if v_upper not in valid_types:
            raise ValueError(f"Type de bac invalide. Doit être parmi: {', '.join(valid_types)}")
        return v_upper


class StudentCreate(StudentBase):
    """Schéma pour la création d'un étudiant"""
    pass


class StudentUpdate(BaseModel):
    """Schéma pour la mise à jour d'un étudiant"""
    nom: Optional[str] = Field(None, min_length=1, max_length=200)
    type_bac: Optional[str] = None
    moyenne_bac: Optional[float] = Field(None, ge=0, le=20)
    budget: Optional[int] = Field(None, ge=0)
    filiere_souhaitee_1: Optional[str] = None
    filiere_souhaitee_2: Optional[str] = None


class StudentResponse(StudentBase):
    """Schéma pour la réponse avec un étudiant"""
    id: int
    
    class Config:
        from_attributes = True


class StudentProfile(BaseModel):
    """Profil étudiant pour les recommandations (avec ou sans structure)"""
    # Données structurées (optionnelles)
    bac: Optional[str] = Field(None, description="Type de bac")
    moyenne: Optional[float] = Field(None, ge=0, le=20, description="Moyenne du bac")
    budget: Optional[int] = Field(None, ge=0, description="Budget annuel")
    filiere: Optional[str] = Field(None, description="Filière souhaitée")
    region: Optional[str] = Field(None, description="Région préférée")
    logement: Optional[bool] = Field(False, description="Besoin de logement")
    mode: Optional[str] = Field(None, description="Mode d'apprentissage (présentiel/distance)")
    
    # Poids des critères (pour le cold start)
    criteria_weights: Optional[Dict[str, float]] = Field(
        default_factory=dict,
        description="Poids des critères (ex: {'budget': 0.8, 'region': 0.5})"
    )
    
    # Texte libre (optionnel)
    text: Optional[str] = Field(None, description="Description textuelle du profil")
    
    @field_validator('mode')
    @classmethod
    def validate_mode(cls, v: Optional[str]) -> Optional[str]:
        """Valide le mode d'apprentissage"""
        if v is not None:
            valid_modes = ['présentiel', 'distance', 'hybride']
            if v.lower() not in valid_modes:
                raise ValueError(f"Mode invalide. Doit être parmi: {', '.join(valid_modes)}")
        return v
