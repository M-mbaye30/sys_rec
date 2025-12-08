"""
Router FastAPI pour les recommandations d'universités.
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.services.recommendation_service import RecommendationService
from app.services.student_service import StudentService
from app.schemas.recommendation_schemas import (
    RecommendationRequest,
    RecommendationResponse,
    UniversityRecommendation
)
from app.schemas.feedback_schemas import FeedbackCreate
from app.utils.logger import setup_logger
from app.utils.exceptions import (
    RecommendationError,
    PDFExtractionError,
    ValidationError
)

logger = setup_logger(__name__)
router = APIRouter(prefix="/api/v1/recommendations", tags=["recommendations"])


@router.post("/smart", response_model=RecommendationResponse)
def generate_smart_recommendations(
    request: RecommendationRequest,
    db: Session = Depends(get_db)
):
    """
    Génère des recommandations intelligentes à partir d'un profil étudiant.
    
    - **profile**: Profil étudiant (texte libre et/ou données structurées)
    - **limit**: Nombre de recommandations (1-20)
    - **include_details**: Inclure les détails du scoring
    
    Returns:
        Liste de recommandations avec contexte extrait
    """
    try:
        service = RecommendationService(db)
        
        # Extraire les données du profil
        user_text = request.profile.text
        structured_data = {
            'bac': request.profile.bac,
            'moyenne': request.profile.moyenne,
            'budget': request.profile.budget,
            'filiere': request.profile.filiere,
            'region': request.profile.region,
            'logement': request.profile.logement,
            'mode': request.profile.mode
        }
        
        # Générer les recommandations
        recommendations, context_extracted, profile_text = service.generate_recommendations(
            user_text=user_text,
            structured_data=structured_data,
            limit=request.limit,
            include_details=request.include_details
        )
        
        # Formater la réponse
        return RecommendationResponse(
            profile_analyzed=profile_text,
            context_extracted=context_extracted,
            recommendations=recommendations,
            count=len(recommendations)
        )
        
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except RecommendationError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=e.message)
    except Exception as e:
        logger.error(f"Erreur inattendue: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Une erreur est survenue lors de la génération des recommandations"
        )


@router.post("/from-file", response_model=RecommendationResponse)
async def generate_recommendations_from_file(
    file: UploadFile = File(...),
    limit: int = 5,
    include_details: bool = True,
    db: Session = Depends(get_db)
):
    """
    Génère des recommandations à partir d'un fichier PDF uploadé.
    
    - **file**: Fichier PDF contenant le profil (CV, lettre de motivation, etc.)
    - **limit**: Nombre de recommandations (1-20)
    - **include_details**: Inclure les détails du scoring
    
    Returns:
        Liste de recommandations avec contexte extrait du PDF
    """
    try:
        # Vérifier que c'est un PDF
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Seuls les fichiers PDF sont acceptés"
            )
        
        # Lire le fichier
        pdf_bytes = await file.read()
        
        # Extraire le texte du PDF
        extracted_text = StudentService.extract_text_from_pdf(pdf_bytes)
        
        # Générer les recommandations
        service = RecommendationService(db)
        recommendations, context_extracted, profile_text = service.generate_recommendations(
            user_text=extracted_text,
            structured_data=None,
            limit=limit,
            include_details=include_details
        )
        
        return RecommendationResponse(
            profile_analyzed=profile_text,
            context_extracted=context_extracted,
            recommendations=recommendations,
            count=len(recommendations)
        )
        
    except PDFExtractionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)
    except RecommendationError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=e.message)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur inattendue: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Une erreur est survenue lors du traitement du fichier"
        )


@router.get("/student/{student_id}", response_model=RecommendationResponse)
def get_recommendations_for_student(
    student_id: int,
    limit: int = 5,
    include_details: bool = True,
    db: Session = Depends(get_db)
):
    """
    Génère des recommandations pour un étudiant existant dans la base.
    
    - **student_id**: ID de l'étudiant
    - **limit**: Nombre de recommandations (1-20)
    - **include_details**: Inclure les détails du scoring
    
    Returns:
        Liste de recommandations personnalisées
    """
    try:
        from app.repositories.student_repository import StudentRepository
        from app.services.embedding_service import get_embedding_service
        
        # Récupérer l'étudiant
        student_repo = StudentRepository(db)
        student = student_repo.get_by_id(student_id)
        
        # Construire le profil textuel
        embedding_service = get_embedding_service()
        profile_text = embedding_service.build_profile_text(
            bac=student.type_bac,
            moyenne=student.moyenne_bac,
            budget=student.budget,
            filiere=student.filiere_souhaitee_1
        )
        
        # Générer les recommandations en utilisant le vecteur existant
        service = RecommendationService(db)
        recommendations, context_extracted, _ = service.generate_recommendations(
            user_text=profile_text,
            structured_data=None,
            limit=limit,
            include_details=include_details
        )
        
        return RecommendationResponse(
            profile_analyzed=f"Profil de {student.nom}",
            context_extracted=context_extracted,
            recommendations=recommendations,
            count=len(recommendations)
        )
        
    except Exception as e:
        if "not found" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Étudiant avec ID {student_id} non trouvé"
            )
        logger.error(f"Erreur: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Une erreur est survenue"
        )

@router.post("/feedback")
def submit_feedback(
    feedback: FeedbackCreate,
    db: Session = Depends(get_db)
):
    """Soumettre un feedback (like/dislike) sur une recommandation"""
    service = RecommendationService(db)
    try:
        service.submit_feedback(feedback)
        return {"status": "success", "message": "Feedback enregistré"}
    except Exception as e:
        logger.error(f"Erreur lors de l'enregistrement du feedback: {str(e)}")
        raise HTTPException(status_code=500, detail="Erreur lors de l'enregistrement du feedback")
