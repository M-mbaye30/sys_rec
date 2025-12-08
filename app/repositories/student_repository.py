"""
Repository pour les étudiants.
Encapsule toutes les opérations d'accès aux données pour les étudiants.
"""
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models import Student
from app.schemas.student_schemas import StudentCreate, StudentUpdate
from app.utils.exceptions import StudentNotFoundError
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class StudentRepository:
    """Repository pour gérer les opérations CRUD des étudiants"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def get_by_id(self, student_id: int) -> Student:
        """
        Récupère un étudiant par son ID.
        
        Args:
            student_id: ID de l'étudiant
            
        Returns:
            Student object
            
        Raises:
            StudentNotFoundError: Si l'étudiant n'existe pas
        """
        student = self.db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise StudentNotFoundError(student_id)
        return student
    
    def create(self, student_data: StudentCreate, profil_vector: List[float]) -> Student:
        """
        Crée un nouvel étudiant.
        
        Args:
            student_data: Données de l'étudiant
            profil_vector: Vecteur du profil étudiant
            
        Returns:
            Student créé
        """
        student = Student(
            nom=student_data.nom,
            type_bac=student_data.type_bac,
            moyenne_bac=student_data.moyenne_bac,
            budget=student_data.budget,
            filiere_souhaitee_1=student_data.filiere_souhaitee_1,
            filiere_souhaitee_2=student_data.filiere_souhaitee_2 or "Non spécifié",
            profil_vector=profil_vector
        )
        
        self.db.add(student)
        self.db.commit()
        self.db.refresh(student)
        
        logger.info(f"Étudiant créé: ID {student.id}, nom: {student.nom}")
        return student
    
    def update(self, student_id: int, student_data: StudentUpdate) -> Student:
        """
        Met à jour un étudiant.
        
        Args:
            student_id: ID de l'étudiant
            student_data: Nouvelles données
            
        Returns:
            Student mis à jour
        """
        student = self.get_by_id(student_id)
        
        # Mettre à jour seulement les champs fournis
        update_data = student_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(student, field, value)
        
        self.db.commit()
        self.db.refresh(student)
        
        logger.info(f"Étudiant mis à jour: ID {student_id}")
        return student
    
    def delete(self, student_id: int) -> None:
        """
        Supprime un étudiant.
        
        Args:
            student_id: ID de l'étudiant
        """
        student = self.get_by_id(student_id)
        self.db.delete(student)
        self.db.commit()
        
        logger.info(f"Étudiant supprimé: ID {student_id}")
    
    def get_all(self, offset: int = 0, limit: int = 20) -> List[Student]:
        """
        Récupère tous les étudiants avec pagination.
        
        Args:
            offset: Décalage pour la pagination
            limit: Nombre maximum de résultats
            
        Returns:
            Liste d'étudiants
        """
        return self.db.query(Student).offset(offset).limit(limit).all()
    
    def count_all(self) -> int:
        """Compte le nombre total d'étudiants"""
        return self.db.query(Student).count()
    
    def find_similar_by_vector(
        self,
        vector: List[float],
        limit: int = 5
    ) -> List[Tuple[int, float]]:
        """
        Trouve les étudiants les plus similaires en utilisant pgvector.
        
        Args:
            vector: Vecteur de recherche
            limit: Nombre de résultats
            
        Returns:
            Liste de tuples (student_id, distance)
        """
        results = self.db.query(
            Student.id,
            Student.profil_vector.cosine_distance(vector).label('distance')
        ).order_by('distance').limit(limit).all()
        
        logger.info(f"Recherche vectorielle étudiants: {len(results)} résultats")
        return [(r.id, r.distance) for r in results]
    
    def get_by_bac_type(self, bac_type: str) -> List[Student]:
        """Récupère tous les étudiants d'un type de bac"""
        return self.db.query(Student).filter(Student.type_bac == bac_type).all()
    
    def get_by_budget_range(self, min_budget: int, max_budget: int) -> List[Student]:
        """Récupère les étudiants dans une fourchette de budget"""
        return self.db.query(Student).filter(
            Student.budget >= min_budget,
            Student.budget <= max_budget
        ).all()
