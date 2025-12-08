"""
Repository pour les universités.
Encapsule toutes les opérations d'accès aux données pour les universités.
"""
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models import University
from app.schemas.university_schemas import UniversityFilter
from app.utils.exceptions import UniversityNotFoundError
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class UniversityRepository:
    """Repository pour gérer les opérations CRUD des universités"""
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def get_by_id(self, university_id: int) -> University:
        """
        Récupère une université par son ID.
        
        Args:
            university_id: ID de l'université
            
        Returns:
            University object
            
        Raises:
            UniversityNotFoundError: Si l'université n'existe pas
        """
        university = self.db.query(University).filter(University.id == university_id).first()
        if not university:
            raise UniversityNotFoundError(university_id)
        return university
    
    def get_all(self, offset: int = 0, limit: int = 20) -> List[University]:
        """
        Récupère toutes les universités avec pagination.
        
        Args:
            offset: Décalage pour la pagination
            limit: Nombre maximum de résultats
            
        Returns:
            Liste d'universités
        """
        return self.db.query(University).offset(offset).limit(limit).all()
    
    def count_all(self) -> int:
        """Compte le nombre total d'universités"""
        return self.db.query(University).count()
    
    def filter(self, filters: UniversityFilter) -> Tuple[List[University], int]:
        """
        Filtre les universités selon les critères fournis.
        
        Args:
            filters: Critères de filtrage
            
        Returns:
            Tuple (liste d'universités, nombre total)
        """
        query = self.db.query(University)
        
        # Appliquer les filtres
        conditions = []
        
        if filters.localisation:
            conditions.append(University.localisation == filters.localisation)
        
        if filters.filiere:
            conditions.append(University.filiere.ilike(f'%{filters.filiere}%'))
        
        if filters.type_etablissement:
            conditions.append(University.type_etablissement == filters.type_etablissement)
        
        if filters.cout_max is not None:
            conditions.append(University.cout_annuel <= filters.cout_max)
        
        if filters.cout_min is not None:
            conditions.append(University.cout_annuel >= filters.cout_min)
        
        if filters.capacite_logement_min is not None:
            conditions.append(University.capacite_logement >= filters.capacite_logement_min)
        
        if filters.classement_max is not None:
            conditions.append(University.classement <= filters.classement_max)
        
        if conditions:
            query = query.filter(and_(*conditions))
        
        # Compter le total
        total = query.count()
        
        # Appliquer pagination
        results = query.offset(filters.offset).limit(filters.limit).all()
        
        logger.info(f"Filtrage universités: {total} résultats trouvés")
        return results, total
    
    def find_similar_by_vector(
        self,
        vector: List[float],
        limit: int = 5,
        filters: dict = None
    ) -> List[Tuple[University, float]]:
        """
        Trouve les universités les plus similaires en utilisant pgvector.
        
        Args:
            vector: Vecteur de recherche
            limit: Nombre de résultats
            filters: Filtres optionnels (budget, région, etc.)
            
        Returns:
            Liste de tuples (University, distance)
        """
        query = self.db.query(
            University,
            University.offre_vector.cosine_distance(vector).label('distance')
        )
        
        # Appliquer les filtres si fournis
        if filters:
            if filters.get('budget'):
                query = query.filter(University.cout_annuel <= filters['budget'] * 1.5)
            
            if filters.get('region'):
                query = query.filter(University.localisation == filters['region'])
            
            if filters.get('logement'):
                query = query.filter(University.capacite_logement > 1000)
            
            if filters.get('type'):
                query = query.filter(University.type_etablissement == filters['type'])
        
        # Trier par distance et limiter
        results = query.order_by('distance').limit(limit).all()
        
        logger.info(f"Recherche vectorielle: {len(results)} universités trouvées")
        return results
    
    def get_by_localisation(self, localisation: str) -> List[University]:
        """Récupère toutes les universités d'une localisation"""
        return self.db.query(University).filter(
            University.localisation == localisation
        ).all()
    
    def get_by_filiere(self, filiere: str) -> List[University]:
        """Récupère toutes les universités proposant une filière"""
        return self.db.query(University).filter(
            University.filiere.ilike(f'%{filiere}%')
        ).all()
    
    def get_public_universities(self) -> List[University]:
        """Récupère toutes les universités publiques"""
        return self.db.query(University).filter(
            University.type_etablissement == 'Public'
        ).all()
    
    def get_affordable_universities(self, budget: int) -> List[University]:
        """Récupère les universités dans le budget"""
        return self.db.query(University).filter(
            University.cout_annuel <= budget
        ).all()
