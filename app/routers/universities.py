"""
Router FastAPI pour la gestion des universités.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.repositories.university_repository import UniversityRepository
from app.schemas.university_schemas import (
    UniversityResponse,
    UniversityFilter,
    UniversitySearchResult
)
from app.utils.logger import setup_logger
from app.utils.exceptions import UniversityNotFoundError

logger = setup_logger(__name__)
router = APIRouter(prefix="/api/v1/universities", tags=["universities"])


@router.get("/", response_model=List[UniversityResponse])
def list_universities(
    offset: int = Query(0, ge=0, description="Offset pour la pagination"),
    limit: int = Query(20, ge=1, le=100, description="Nombre de résultats"),
    localisation: Optional[str] = Query(None, description="Filtrer par localisation"),
    filiere: Optional[str] = Query(None, description="Filtrer par filière"),
    type_etablissement: Optional[str] = Query(None, description="Public ou Privé"),
    cout_max: Optional[int] = Query(None, ge=0, description="Coût maximum"),
    db: Session = Depends(get_db)
):
    """
    Liste toutes les universités avec filtres optionnels.
    
    - **offset**: Décalage pour la pagination
    - **limit**: Nombre maximum de résultats (max 100)
    - **localisation**: Filtrer par ville/région
    - **filiere**: Filtrer par filière
    - **type_etablissement**: Public ou Privé
    - **cout_max**: Coût annuel maximum
    
    Returns:
        Liste d'universités
    """
    try:
        repo = UniversityRepository(db)
        
        # Si des filtres sont fournis, utiliser la méthode filter
        if any([localisation, filiere, type_etablissement, cout_max]):
            filters = UniversityFilter(
                localisation=localisation,
                filiere=filiere,
                type_etablissement=type_etablissement,
                cout_max=cout_max,
                offset=offset,
                limit=limit
            )
            universities, total = repo.filter(filters)
        else:
            universities = repo.get_all(offset=offset, limit=limit)
            total = repo.count_all()
        
        return [UniversityResponse.model_validate(u) for u in universities]
        
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la récupération des universités"
        )


@router.get("/{university_id}", response_model=UniversityResponse)
def get_university(
    university_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère une université par son ID.
    
    - **university_id**: ID de l'université
    
    Returns:
        Informations complètes de l'université
    """
    try:
        repo = UniversityRepository(db)
        university = repo.get_by_id(university_id)
        return UniversityResponse.model_validate(university)
        
    except UniversityNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la récupération de l'université"
        )


@router.get("/search/by-location/{location}", response_model=List[UniversityResponse])
def search_by_location(
    location: str,
    db: Session = Depends(get_db)
):
    """
    Recherche les universités dans une localisation donnée.
    
    - **location**: Nom de la ville/région
    
    Returns:
        Liste des universités dans cette localisation
    """
    try:
        repo = UniversityRepository(db)
        universities = repo.get_by_localisation(location)
        
        if not universities:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucune université trouvée à {location}"
            )
        
        return [UniversityResponse.model_validate(u) for u in universities]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la recherche"
        )


@router.get("/search/by-field/{field}", response_model=List[UniversityResponse])
def search_by_field(
    field: str,
    db: Session = Depends(get_db)
):
    """
    Recherche les universités proposant une filière donnée.
    
    - **field**: Nom de la filière
    
    Returns:
        Liste des universités proposant cette filière
    """
    try:
        repo = UniversityRepository(db)
        universities = repo.get_by_filiere(field)
        
        if not universities:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucune université trouvée pour la filière {field}"
            )
        
        return [UniversityResponse.model_validate(u) for u in universities]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la recherche"
        )


@router.get("/budget/{max_budget}", response_model=List[UniversityResponse])
def get_affordable_universities(
    max_budget: int,
    db: Session = Depends(get_db)
):
    """
    Récupère les universités dans un budget donné.
    
    - **max_budget**: Budget maximum annuel en FCFA
    
    Returns:
        Liste des universités accessibles
    """
    try:
        repo = UniversityRepository(db)
        universities = repo.get_affordable_universities(max_budget)
        
        if not universities:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucune université trouvée pour un budget de {max_budget} FCFA"
            )
        
        return [UniversityResponse.model_validate(u) for u in universities]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la recherche"
        )
