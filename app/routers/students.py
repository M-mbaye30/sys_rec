"""
Router FastAPI pour la gestion des étudiants.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.repositories.student_repository import StudentRepository
from app.services.embedding_service import get_embedding_service
from app.schemas.student_schemas import (
    StudentCreate,
    StudentUpdate,
    StudentResponse
)
from app.utils.logger import setup_logger
from app.utils.exceptions import StudentNotFoundError, ValidationError

logger = setup_logger(__name__)
router = APIRouter(prefix="/api/v1/students", tags=["students"])


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db)
):
    """
    Crée un nouvel étudiant dans la base de données.
    
    - **student_data**: Informations de l'étudiant
    
    Returns:
        Étudiant créé avec son ID
    """
    try:
        # Vectoriser le profil
        embedding_service = get_embedding_service()
        profile_text = embedding_service.build_profile_text(
            bac=student_data.type_bac,
            moyenne=student_data.moyenne_bac,
            budget=student_data.budget,
            filiere=student_data.filiere_souhaitee_1
        )
        profil_vector = embedding_service.encode_text(profile_text)
        
        # Créer l'étudiant
        repo = StudentRepository(db)
        student = repo.create(student_data, profil_vector)
        
        return StudentResponse.model_validate(student)
        
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Erreur création étudiant: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la création de l'étudiant"
        )


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Récupère un étudiant par son ID.
    
    - **student_id**: ID de l'étudiant
    
    Returns:
        Informations de l'étudiant
    """
    try:
        repo = StudentRepository(db)
        student = repo.get_by_id(student_id)
        return StudentResponse.model_validate(student)
        
    except StudentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la récupération de l'étudiant"
        )


@router.get("/", response_model=List[StudentResponse])
def list_students(
    offset: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Liste tous les étudiants avec pagination.
    
    - **offset**: Décalage pour la pagination
    - **limit**: Nombre maximum de résultats (max 100)
    
    Returns:
        Liste d'étudiants
    """
    try:
        if limit > 100:
            limit = 100
            
        repo = StudentRepository(db)
        students = repo.get_all(offset=offset, limit=limit)
        return [StudentResponse.model_validate(s) for s in students]
        
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la récupération des étudiants"
        )


@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db: Session = Depends(get_db)
):
    """
    Met à jour un étudiant existant.
    
    - **student_id**: ID de l'étudiant
    - **student_data**: Nouvelles données (seulement les champs à modifier)
    
    Returns:
        Étudiant mis à jour
    """
    try:
        repo = StudentRepository(db)
        student = repo.update(student_id, student_data)
        return StudentResponse.model_validate(student)
        
    except StudentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la mise à jour de l'étudiant"
        )


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db)
):
    """
    Supprime un étudiant.
    
    - **student_id**: ID de l'étudiant à supprimer
    """
    try:
        repo = StudentRepository(db)
        repo.delete(student_id)
        
    except StudentNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except Exception as e:
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la suppression de l'étudiant"
        )
